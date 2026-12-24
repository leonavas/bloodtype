#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/eventfd.h>
#include <sys/wait.h>
#include <unistd.h>

#define FILMS 24
#define SLOTS 3
#define MOST_SIDE 8192u

struct film {
    bool used, stop, ended;
    int fd;
    pid_t pid;
    pthread_t thread;
    pthread_mutex_t lock;
    pthread_cond_t room;
    uint8_t *px[SLOTS];
    size_t cap[SLOTS];
    uint32_t w[SLOTS], h[SLOTS];
    int head, count;
};

static struct film films[FILMS];
static int news = -1;

int32_t film_news(void) {
    if (news < 0) news = eventfd(0, EFD_CLOEXEC | EFD_NONBLOCK);
    return news;
}
static void tell(void) { uint64_t one = 1; if (news >= 0) (void)!write(news, &one, sizeof one); }

static bool fill(int fd, uint8_t *to, size_t n) {
    while (n > 0) {
        ssize_t r = read(fd, to, n);
        if (r < 0 && errno == EINTR) continue;
        if (r <= 0) return false;
        to += r;
        n -= (size_t)r;
    }
    return true;
}

// Each frame comes as a PAM picture, so it says its own size.
static bool head(int fd, uint32_t *w, uint32_t *h) {
    char line[64];
    *w = *h = 0;
    for (int lines = 0; lines < 12; lines++) {
        size_t n = 0;
        for (;;) {
            char c;
            if (!fill(fd, (uint8_t *)&c, 1)) return false;
            if (c == '\n') break;
            if (n + 1 < sizeof line) line[n++] = c;
        }
        line[n] = 0;
        if (strcmp(line, "ENDHDR") == 0) return *w > 0 && *h > 0 && *w <= MOST_SIDE && *h <= MOST_SIDE;
        (void)sscanf(line, "WIDTH %u", w);
        (void)sscanf(line, "HEIGHT %u", h);
    }
    return false;
}

static void *reader(void *arg) {
    struct film *f = arg;
    for (;;) {
        pthread_mutex_lock(&f->lock);
        while (f->count == SLOTS && !f->stop) pthread_cond_wait(&f->room, &f->lock);
        int at = (f->head + f->count) % SLOTS;
        bool stop = f->stop;
        pthread_mutex_unlock(&f->lock);
        uint32_t w, h;
        if (stop || !head(f->fd, &w, &h)) break;
        size_t n = (size_t)w * h * 4u;
        if (f->cap[at] < n) {
            uint8_t *p = realloc(f->px[at], n);
            if (!p) break;
            f->px[at] = p;
            f->cap[at] = n;
        }
        if (!fill(f->fd, f->px[at], n)) break;
        pthread_mutex_lock(&f->lock);
        f->w[at] = w;
        f->h[at] = h;
        bool first = f->count++ == 0;
        pthread_mutex_unlock(&f->lock);
        if (first) tell();
    }
    pthread_mutex_lock(&f->lock);
    f->ended = true;
    pthread_mutex_unlock(&f->lock);
    tell();
    return NULL;
}

// argv is NUL separated; the program writes PAM pictures to its standard output.
int32_t film_open(const uint8_t *argv, uint64_t len) {
    int at = 0, p[2], n = 0;
    while (at < FILMS && films[at].used) at++;
    if (at == FILMS) return -1;
    struct film *f = &films[at];
    char *buf = malloc(len + 1u);
    char *av[96];
    if (!buf) return -1;
    memcpy(buf, argv, len);
    buf[len] = 0;
    for (uint64_t i = 0; i < len && n < 95; i += strlen(buf + i) + 1u) av[n++] = buf + i;
    av[n] = NULL;
    if (n == 0 || pipe2(p, O_CLOEXEC) != 0) { free(buf); return -1; }
    int null = open("/dev/null", O_RDWR | O_CLOEXEC);
    pid_t pid = vfork();
    if (pid == 0) {
        dup2(null, 0);
        dup2(p[1], 1);
        dup2(null, 2);
        execvp(av[0], av);
        _exit(127);
    }
    free(buf);
    close(p[1]);
    if (null >= 0) close(null);
    if (pid < 0) { close(p[0]); return -1; }
    (void)fcntl(p[0], F_SETPIPE_SZ, 1 << 20);
    memset(f, 0, sizeof *f);
    f->fd = p[0];
    f->pid = pid;
    pthread_mutex_init(&f->lock, NULL);
    pthread_cond_init(&f->room, NULL);
    if (pthread_create(&f->thread, NULL, reader, f) != 0) { kill(pid, SIGKILL); waitpid(pid, NULL, 0); close(p[0]); return -1; }
    f->used = true;
    return at;
}

// Size of the next frame as w << 32 | h, 0 when it has not come, all ones after the last one.
uint64_t film_next(int32_t at) {
    if (at < 0 || at >= FILMS || !films[at].used) return UINT64_MAX;
    struct film *f = &films[at];
    pthread_mutex_lock(&f->lock);
    uint64_t r = f->count > 0 ? (uint64_t)f->w[f->head] << 32 | f->h[f->head] : f->ended ? UINT64_MAX : 0;
    pthread_mutex_unlock(&f->lock);
    return r;
}

// Takes the next frame away; copies it when `out` has room for it.
void film_take(int32_t at, uint8_t *out, uint64_t cap) {
    if (at < 0 || at >= FILMS || !films[at].used) return;
    struct film *f = &films[at];
    pthread_mutex_lock(&f->lock);
    int k = f->count > 0 ? f->head : -1;
    pthread_mutex_unlock(&f->lock);
    if (k < 0) return;
    size_t n = (size_t)f->w[k] * f->h[k] * 4u;
    if (cap >= n) memcpy(out, f->px[k], n);
    pthread_mutex_lock(&f->lock);
    f->head = (f->head + 1) % SLOTS;
    f->count--;
    pthread_cond_signal(&f->room);
    pthread_mutex_unlock(&f->lock);
}

void film_close(int32_t at) {
    if (at < 0 || at >= FILMS || !films[at].used) return;
    struct film *f = &films[at];
    pthread_mutex_lock(&f->lock);
    f->stop = true;
    pthread_cond_signal(&f->room);
    pthread_mutex_unlock(&f->lock);
    kill(f->pid, SIGKILL);
    pthread_join(f->thread, NULL);
    waitpid(f->pid, NULL, 0);
    close(f->fd);
    for (int i = 0; i < SLOTS; i++) free(f->px[i]);
    pthread_mutex_destroy(&f->lock);
    pthread_cond_destroy(&f->room);
    memset(f, 0, sizeof *f);
}
