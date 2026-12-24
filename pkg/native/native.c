#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <signal.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <sys/file.h>
#include <sys/inotify.h>
#include <sys/stat.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <sys/un.h>
#include <poll.h>
#include <unistd.h>

// argv is NUL separated. The child gets one socket as stdin and stdout; stderr is inherited.
int32_t native_spawn(const uint8_t *argv, uint64_t len, uint32_t *pid_out, uint64_t pid_n) {
    char *buf = malloc(len + 1u);
    char *av[128];
    int sv[2], n = 0;
    if (!buf || pid_n < 1u) { free(buf); return -ENOMEM; }
    memcpy(buf, argv, len);
    buf[len] = 0;
    for (uint64_t i = 0; i < len && n < 127; i += strlen(buf + i) + 1u) av[n++] = buf + i;
    av[n] = NULL;
    if (n == 0 || socketpair(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0, sv) != 0) { free(buf); return -errno; }
    pid_t pid = vfork();
    if (pid == 0) {
        dup2(sv[1], 0);
        dup2(sv[1], 1);
        execvp(av[0], av);
        _exit(127);
    }
    int e = errno;
    free(buf);
    close(sv[1]);
    if (pid < 0) { close(sv[0]); return -e; }
    (void)fcntl(sv[0], F_SETFL, O_NONBLOCK);
    pid_out[0] = (uint32_t)pid;
    return sv[0];
}

// Bytes read, 0 at end of file, -EAGAIN when there is nothing now, another -errno on failure.
int64_t native_read(int32_t fd, uint8_t *buf, uint64_t cap) {
    ssize_t r;
    do r = read(fd, buf, cap); while (r < 0 && errno == EINTR);
    return r < 0 ? -errno : r;
}

// Bytes the kernel took, or -errno. The caller keeps the rest and retries.
int64_t native_write(int32_t fd, const uint8_t *buf, uint64_t len) {
    ssize_t r;
    do r = send(fd, buf, len, MSG_NOSIGNAL | MSG_DONTWAIT); while (r < 0 && errno == EINTR);
    if (r < 0 && errno == ENOTSOCK) r = write(fd, buf, len);
    return r < 0 ? -errno : r;
}

// Half-close: the child sees end of file on stdin and its output can still be read.
void native_finish_write(int32_t fd) { (void)shutdown(fd, SHUT_WR); }
void native_close(int32_t fd) { if (fd >= 0) close(fd); }

// Exit code, 256 + signal, or -1 while it runs.
int32_t native_reap(uint32_t pid) {
    int st = 0;
    pid_t r = waitpid((pid_t)pid, &st, WNOHANG);
    if (r == 0) return -1;
    if (r < 0) return 255;
    return WIFEXITED(st) ? WEXITSTATUS(st) : 256 + WTERMSIG(st);
}
void native_kill(uint32_t pid, int32_t sig) { if (pid > 1u) (void)kill((pid_t)pid, sig); }

// One inotify descriptor on one directory: entries created, moved, written, deleted.
int32_t native_watch_dir(const uint8_t *path, uint64_t len) {
    char p[4096];
    if (len >= sizeof(p)) return -ENAMETOOLONG;
    memcpy(p, path, len);
    p[len] = 0;
    int fd = inotify_init1(IN_NONBLOCK | IN_CLOEXEC);
    if (fd < 0) return -errno;
    if (inotify_add_watch(fd, p, IN_CREATE | IN_MOVED_TO | IN_CLOSE_WRITE | IN_DELETE | IN_ONLYDIR) < 0) {
        int e = errno;
        close(fd);
        return -e;
    }
    return fd;
}

uint64_t native_pipe(void) {
    int p[2];
    if (pipe2(p, O_CLOEXEC | O_NONBLOCK) != 0) return UINT64_MAX;
    return (uint64_t)(uint32_t)p[0] | (uint64_t)(uint32_t)p[1] << 32;
}

// Listening fd for the first process. -1 after the message went to a live one, or on failure.
int32_t native_single_instance(const uint8_t *path, uint64_t len, const uint8_t *msg, uint64_t mlen) {
    struct sockaddr_un a = { .sun_family = AF_UNIX };
    if (len >= sizeof(a.sun_path)) return -1;
    memcpy(a.sun_path, path, len);
    int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0);
    if (fd < 0) return -1;
    if (connect(fd, (struct sockaddr *)&a, sizeof(a)) == 0) {
        (void)!send(fd, msg, mlen, MSG_NOSIGNAL);
        close(fd);
        return -1;
    }
    unlink(a.sun_path);
    mode_t old = umask(0077);
    int bad = bind(fd, (struct sockaddr *)&a, sizeof(a)) != 0 || listen(fd, 8) != 0;
    umask(old);
    if (bad) { close(fd); return -1; }
    (void)fcntl(fd, F_SETFL, O_NONBLOCK);
    return fd;
}

int64_t native_accept_read(int32_t fd, uint8_t *buf, uint64_t cap) {
    int c = accept4(fd, NULL, NULL, SOCK_CLOEXEC);
    if (c < 0) return -errno;
    uint64_t n = 0;
    struct pollfd p = { .fd = c, .events = POLLIN };
    while (n < cap && poll(&p, 1, 200) > 0) {
        ssize_t r = read(c, buf + n, cap - n);
        if (r <= 0) break;
        n += (uint64_t)r;
    }
    close(c);
    return (int64_t)n;
}

// ---- local sockets with a door policy ----

static int32_t native_same_user(int fd) {
    struct ucred who;
    socklen_t n = sizeof(who);
    return getsockopt(fd, SOL_SOCKET, SO_PEERCRED, &who, &n) == 0 && who.uid == geteuid();
}

static int32_t native_address(struct sockaddr_un *a, const uint8_t *path, uint64_t len) {
    memset(a, 0, sizeof(*a));
    a->sun_family = AF_UNIX;
    if (len == 0 || len >= sizeof(a->sun_path) || memchr(path, 0, len)) return -ENAMETOOLONG;
    memcpy(a->sun_path, path, len);
    return 0;
}

// The lock file, not the socket, says who is first: two programs that start together cannot both win.
int32_t native_listen(const uint8_t *path, uint64_t len) {
    struct sockaddr_un a;
    char lock[sizeof(a.sun_path) + 8];
    int32_t bad = native_address(&a, path, len);
    if (bad) return bad;
    memcpy(lock, a.sun_path, len);
    memcpy(lock + len, ".lock", 6);
    int held = open(lock, O_RDWR | O_CREAT | O_CLOEXEC | O_NOFOLLOW, 0600);
    if (held < 0) return -errno;
    if (flock(held, LOCK_EX | LOCK_NB) != 0) { close(held); return -EADDRINUSE; }
    int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC | SOCK_NONBLOCK, 0);
    if (fd < 0) { int e = errno; close(held); return -e; }
    unlink(a.sun_path);
    mode_t old = umask(0177);
    int failed = bind(fd, (struct sockaddr *)&a, sizeof(a)) != 0 || listen(fd, 16) != 0;
    int e = errno;
    umask(old);
    if (failed) { close(fd); close(held); return -e; }
    return fd;
}

int32_t native_accept(int32_t listener) {
    int c = accept4(listener, NULL, NULL, SOCK_CLOEXEC | SOCK_NONBLOCK);
    if (c < 0) return -errno;
    if (!native_same_user(c)) { close(c); return -EPERM; }
    return c;
}

int32_t native_connect(const uint8_t *path, uint64_t len) {
    struct sockaddr_un a;
    int32_t bad = native_address(&a, path, len);
    if (bad) return bad;
    int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC | SOCK_NONBLOCK, 0);
    if (fd < 0) return -errno;
    int e = 0;
    for (int i = 0; i < 50; i++) {
        e = connect(fd, (struct sockaddr *)&a, sizeof(a)) == 0 ? 0 : errno;
        if (e == EISCONN) e = 0;
        if (e != EAGAIN && e != EINTR) break;
        (void)poll(NULL, 0, 20);
    }
    if (e == EINPROGRESS || e == EALREADY) {
        struct pollfd p = { .fd = fd, .events = POLLOUT };
        socklen_t n = sizeof(e);
        if (poll(&p, 1, 1000) != 1) e = ETIMEDOUT;
        else if (getsockopt(fd, SOL_SOCKET, SO_ERROR, &e, &n) != 0) e = errno;
    }
    if (e == 0 && !native_same_user(fd)) e = EPERM;
    if (e != 0) { close(fd); return -e; }
    return fd;
}

int32_t native_wait(int32_t fd, int32_t ms) {
    struct pollfd p = { .fd = fd, .events = POLLIN };
    return poll(&p, 1, ms) > 0;
}

int64_t native_program(uint8_t *out, uint64_t cap) { return readlink("/proc/self/exe", (char *)out, cap); }

int64_t native_whole(const uint8_t *path, uint64_t len, uint8_t *out, uint64_t cap) {
    char in[PATH_MAX], full[PATH_MAX];
    if (len >= sizeof(in)) return -1;
    memcpy(in, path, len);
    in[len] = 0;
    if (!realpath(in, full)) return -1;
    size_t n = strlen(full);
    if (n > cap) return -1;
    memcpy(out, full, n);
    return (int64_t)n;
}
