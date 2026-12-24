// Test pointer for a nested wlroots compositor. Reads lines: move X Y (W H output pixels set with argv),
// press|release left|right|middle, wheel DY, finger DX DY, stop, sleep MS.
#include "vp.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <wayland-client.h>
static struct zwlr_virtual_pointer_manager_v1 *mgr;
static void add(void *d, struct wl_registry *r, uint32_t n, const char *i, uint32_t v) {
    (void)d; (void)v;
    if (!strcmp(i, "zwlr_virtual_pointer_manager_v1")) mgr = wl_registry_bind(r, n, &zwlr_virtual_pointer_manager_v1_interface, 1);
}
static void del(void *d, struct wl_registry *r, uint32_t n) { (void)d; (void)r; (void)n; }
static const struct wl_registry_listener L = { add, del };
static uint32_t ms(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (uint32_t)(t.tv_sec * 1000 + t.tv_nsec / 1000000); }
int main(int c, char **v) {
    int W = c > 1 ? atoi(v[1]) : 1280, H = c > 2 ? atoi(v[2]) : 800;
    struct wl_display *d = wl_display_connect(NULL);
    if (!d) return 1;
    wl_registry_add_listener(wl_display_get_registry(d), &L, NULL);
    wl_display_roundtrip(d);
    if (!mgr) return 2;
    struct zwlr_virtual_pointer_v1 *p = zwlr_virtual_pointer_manager_v1_create_virtual_pointer(mgr, NULL);
    wl_display_roundtrip(d);
    char l[256], a[32], b[32];
    while (fgets(l, sizeof l, stdin)) {
        double x = 0, y = 0;
        a[0] = b[0] = 0;
        sscanf(l, "%31s %31s", a, b);
        sscanf(l, "%*s %lf %lf", &x, &y);
        uint32_t btn = b[0] == 'r' ? 0x111 : b[0] == 'm' ? 0x112 : 0x110;
        if (!strcmp(a, "move")) zwlr_virtual_pointer_v1_motion_absolute(p, ms(), (uint32_t)x, (uint32_t)y, W, H);
        else if (!strcmp(a, "press")) zwlr_virtual_pointer_v1_button(p, ms(), btn, 1);
        else if (!strcmp(a, "release")) zwlr_virtual_pointer_v1_button(p, ms(), btn, 0);
        else if (!strcmp(a, "wheel")) { zwlr_virtual_pointer_v1_axis_source(p, 0); zwlr_virtual_pointer_v1_axis_discrete(p, ms(), 0, wl_fixed_from_double(x), x > 0 ? 1 : -1); }
        else if (!strcmp(a, "finger")) { zwlr_virtual_pointer_v1_axis_source(p, 1); if (x) zwlr_virtual_pointer_v1_axis(p, ms(), 1, wl_fixed_from_double(x)); if (y) zwlr_virtual_pointer_v1_axis(p, ms(), 0, wl_fixed_from_double(y)); }
        else if (!strcmp(a, "stop")) { zwlr_virtual_pointer_v1_axis_source(p, 1); zwlr_virtual_pointer_v1_axis_stop(p, ms(), 0); }
        else if (!strcmp(a, "sleep")) { wl_display_roundtrip(d); usleep((useconds_t)(x * 1000)); continue; }
        zwlr_virtual_pointer_v1_frame(p);
        wl_display_flush(d);
        usleep(8000);
    }
    wl_display_roundtrip(d);
    return 0;
}
