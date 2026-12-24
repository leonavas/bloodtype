#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <sys/mman.h>
#include <unistd.h>

static const uint8_t regular[] = {
#embed "fonts/Phosphor.ttf"
};
static const uint8_t fill[] = {
#embed "fonts/Phosphor-Fill.ttf"
};
static const uint8_t bold[] = {
#embed "fonts/Phosphor-Bold.ttf"
};

// The text system opens fonts by path only, so the embedded file is served from memory through /proc.
uint32_t kit_icon_font(uint32_t which, uint8_t *out, uint64_t cap) {
    const uint8_t *data = which == 0 ? regular : which == 1 ? fill : bold;
    size_t n = which == 0 ? sizeof regular : which == 1 ? sizeof fill : sizeof bold;
    int fd = memfd_create("bloody-icons", MFD_CLOEXEC);
    if (fd < 0) return 0;
    for (size_t at = 0; at < n;) {
        ssize_t w = write(fd, data + at, n - at);
        if (w <= 0) { close(fd); return 0; }
        at += (size_t)w;
    }
    int len = snprintf((char *)out, cap, "/proc/self/fd/%d", fd);
    return len > 0 && (uint64_t)len < cap ? (uint32_t)len : 0;
}
