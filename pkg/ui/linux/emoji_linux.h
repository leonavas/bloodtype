// Color emoji and per-character font fallback shared by the rasterizing shaper (text_linux.c) and
// the width measurer (wgpu_linux.c), so both answer the same advances.
#pragma once
#include <stdint.h>
#include <stdbool.h>

#define UI_DYN_FALLBACKS 24u

typedef struct {
    uint32_t gid;
    uint32_t cluster;
    float    adv, dx, dy;
} UiEmojiGlyph;

// Bytes of the emoji run starting at `at`, 0 when the text there is not emoji.
uint32_t ui_emoji_run(const uint8_t *s, uint32_t len, uint32_t at);
// First offset past `at` where an emoji run starts, or len.
uint32_t ui_emoji_next(const uint8_t *s, uint32_t len, uint32_t at);
// Shapes s[at..at+n) with the color emoji font at `px` pixels per em. 0 when there is no such font.
uint32_t ui_emoji_shape(const uint8_t *s, uint32_t len, uint32_t at, uint32_t n, float px, UiEmojiGlyph *out, uint32_t cap, float *width);
// Premultiplied sRGB RGBA of an emoji glyph at `px`; caller frees *rgba.
bool ui_emoji_raster(uint32_t gid, float px, uint8_t **rgba, uint32_t *w, uint32_t *h, int *left, int *top);
// Index of a system font that draws cp (UINT32_MAX when none does), its file, and the advance at px.
uint32_t ui_dyn_fallback(uint32_t cp, const char **path, int *index);
float ui_dyn_advance(uint32_t dyn, uint32_t cp, float px);
