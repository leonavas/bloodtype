#include "ui_linux.h"
#include "emoji_linux.h"
#if UI_LINUX_HAS_TEXT
#include <math.h>
#include <pthread.h>
#include <stdlib.h>
#include <string.h>
#include <fontconfig/fontconfig.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include <hb.h>
#include <hb-ft.h>

static pthread_mutex_t g_mu = PTHREAD_MUTEX_INITIALIZER;
static FT_Library g_ft;
static bool g_tried;
static FT_Face g_face;
static hb_font_t *g_hb;
static hb_buffer_t *g_buf;
static float g_ppem;

typedef struct { char path[1024]; int index; FT_Face ft; } DynFace;
static DynFace g_dyn[UI_DYN_FALLBACKS];
static uint32_t g_dyn_n;
#define MISS_CAP 256u
static uint32_t g_miss[MISS_CAP];

static uint32_t cp_at(const uint8_t *s, uint32_t len, uint32_t at, uint32_t *n) {
    uint8_t b = s[at];
    uint32_t need = b < 0x80 ? 1 : (b >> 5) == 6 ? 2 : (b >> 4) == 14 ? 3 : (b >> 3) == 30 ? 4 : 1;
    if (at + need > len) need = 1;
    *n = need;
    if (need == 1) return b;
    uint32_t cp = b & (0xFFu >> (need + 1));
    for (uint32_t i = 1; i < need; i++) cp = (cp << 6) | (s[at + i] & 0x3Fu);
    return cp;
}

// Emoji_Presentation=Yes outside the pictograph planes.
static bool bmp_emoji(uint32_t c) {
    static const uint16_t r[][2] = {
        {0x231A,0x231B},{0x23E9,0x23EC},{0x23F0,0x23F0},{0x23F3,0x23F3},{0x25FD,0x25FE},{0x2614,0x2615},{0x2648,0x2653},
        {0x267F,0x267F},{0x2693,0x2693},{0x26A1,0x26A1},{0x26AA,0x26AB},{0x26BD,0x26BE},{0x26C4,0x26C5},{0x26CE,0x26CE},
        {0x26D4,0x26D4},{0x26EA,0x26EA},{0x26F2,0x26F3},{0x26F5,0x26F5},{0x26FA,0x26FA},{0x26FD,0x26FD},{0x2705,0x2705},
        {0x270A,0x270B},{0x2728,0x2728},{0x274C,0x274C},{0x274E,0x274E},{0x2753,0x2755},{0x2757,0x2757},{0x2795,0x2797},
        {0x27B0,0x27B0},{0x27BF,0x27BF},{0x2B1B,0x2B1C},{0x2B50,0x2B50},{0x2B55,0x2B55},
    };
    for (size_t i = 0; i < sizeof(r) / sizeof(r[0]); i++) if (c >= r[i][0] && c <= r[i][1]) return true;
    return false;
}

static bool plane_emoji(uint32_t c) {
    return (c >= 0x1F300 && c <= 0x1F64F) || (c >= 0x1F680 && c <= 0x1F6FF) || (c >= 0x1F7E0 && c <= 0x1F7EB) ||
           (c >= 0x1F900 && c <= 0x1FAFF) || c == 0x1F004 || c == 0x1F0CF || c == 0x1F18E || (c >= 0x1F191 && c <= 0x1F19A) ||
           (c >= 0x1F1E6 && c <= 0x1F1FF) || c == 0x1F201 || c == 0x1F21A || c == 0x1F22F || (c >= 0x1F232 && c <= 0x1F236) ||
           (c >= 0x1F238 && c <= 0x1F23A) || c == 0x1F250 || c == 0x1F251;
}

static uint32_t one_emoji(const uint8_t *s, uint32_t len, uint32_t at) {
    if (at >= len) return 0;
    if (s[at] < 0x80 && !((s[at] >= '0' && s[at] <= '9') || s[at] == '#' || s[at] == '*')) return 0;
    uint32_t n = 0, c = cp_at(s, len, at, &n);
    uint32_t p = at + n, m = 0;
    bool vs = p < len && cp_at(s, len, p, &m) == 0xFE0F;
    if (c < 0x80) {
        if (vs) p += m;
        return p < len && cp_at(s, len, p, &m) == 0x20E3 ? p + m - at : 0;
    }
    if (p < len && cp_at(s, len, p, &m) == 0xFE0E) return 0;
    uint32_t next = p < len ? cp_at(s, len, p, &m) : 0;
    bool tone = next >= 0x1F3FB && next <= 0x1F3FF;
    if (!plane_emoji(c) && !bmp_emoji(c) && !((vs || tone) && c >= 0xA9)) return 0;
    if (c >= 0x1F1E6 && c <= 0x1F1FF && p < len) {
        uint32_t c2 = cp_at(s, len, p, &m);
        if (c2 >= 0x1F1E6 && c2 <= 0x1F1FF) return p + m - at;
    }
    while (p < len) {
        uint32_t c2 = cp_at(s, len, p, &m);
        if (c2 == 0xFE0F || (c2 >= 0x1F3FB && c2 <= 0x1F3FF) || (c2 >= 0xE0020 && c2 <= 0xE007F)) { p += m; continue; }
        if (c2 == 0x200D && p + m < len) {
            uint32_t k = 0;
            (void)cp_at(s, len, p + m, &k);
            p += m + k;
            continue;
        }
        break;
    }
    return p - at;
}

uint32_t ui_emoji_run(const uint8_t *s, uint32_t len, uint32_t at) {
    uint32_t p = at, n;
    while ((n = one_emoji(s, len, p)) > 0) p += n;
    return p - at;
}

uint32_t ui_emoji_next(const uint8_t *s, uint32_t len, uint32_t at) {
    while (at < len) {
        if (one_emoji(s, len, at)) return at;
        uint32_t n = 1;
        (void)cp_at(s, len, at, &n);
        at += n;
    }
    return len;
}

static bool lib_locked(void) { return g_ft || FT_Init_FreeType(&g_ft) == 0; }

static bool emoji_locked(void) {
    if (g_tried) return g_hb != NULL;
    g_tried = true;
    if (!lib_locked()) return false;
    FcPattern *pat = FcNameParse((const FcChar8 *)"emoji:color=true");
    if (!pat) return false;
    FcConfigSubstitute(NULL, pat, FcMatchPattern);
    FcDefaultSubstitute(pat);
    FcResult res = FcResultNoMatch;
    FcPattern *m = FcFontMatch(NULL, pat, &res);
    FcChar8 *file = NULL;
    int ix = 0;
    if (m && FcPatternGetString(m, FC_FILE, 0, &file) == FcResultMatch) {
        (void)FcPatternGetInteger(m, FC_INDEX, 0, &ix);
        if (FT_New_Face(g_ft, (const char *)file, ix, &g_face) == 0) {
            if (FT_HAS_COLOR(g_face) && g_face->num_fixed_sizes > 0 && FT_Select_Size(g_face, 0) == 0) {
                g_ppem = (float)g_face->size->metrics.y_ppem;
                g_hb = hb_ft_font_create_referenced(g_face);
                hb_ft_font_set_load_flags(g_hb, FT_LOAD_DEFAULT | FT_LOAD_COLOR);
                g_buf = hb_buffer_create();
            } else {
                FT_Done_Face(g_face);
                g_face = NULL;
            }
        }
    }
    if (m) FcPatternDestroy(m);
    FcPatternDestroy(pat);
    return g_hb != NULL;
}

uint32_t ui_emoji_shape(const uint8_t *s, uint32_t len, uint32_t at, uint32_t n, float px, UiEmojiGlyph *out, uint32_t cap, float *width) {
    *width = 0.0f;
    pthread_mutex_lock(&g_mu);
    if (!emoji_locked() || len > 0x7FFFFFFFu) { pthread_mutex_unlock(&g_mu); return 0; }
    hb_buffer_clear_contents(g_buf);
    hb_buffer_add_utf8(g_buf, (const char *)s, (int)len, at, (int)n);
    hb_buffer_guess_segment_properties(g_buf);
    hb_shape(g_hb, g_buf, NULL, 0);
    unsigned count = 0;
    const hb_glyph_info_t *info = hb_buffer_get_glyph_infos(g_buf, &count);
    const hb_glyph_position_t *pos = hb_buffer_get_glyph_positions(g_buf, &count);
    float k = px / g_ppem, w = 0.0f;
    uint32_t o = 0;
    for (unsigned i = 0; i < count; i++) {
        float adv = (float)pos[i].x_advance / 64.0f * k;
        if (out && o < cap) out[o++] = (UiEmojiGlyph){ info[i].codepoint, info[i].cluster, adv, (float)pos[i].x_offset / 64.0f * k, (float)pos[i].y_offset / 64.0f * k };
        else if (!out) o++;
        w += adv;
    }
    *width = w;
    pthread_mutex_unlock(&g_mu);
    return o;
}

bool ui_emoji_raster(uint32_t gid, float px, uint8_t **rgba, uint32_t *w, uint32_t *h, int *left, int *top) {
    bool ok = false;
    pthread_mutex_lock(&g_mu);
    if (emoji_locked() && FT_Load_Glyph(g_face, gid, FT_LOAD_DEFAULT | FT_LOAD_COLOR | FT_LOAD_RENDER) == 0) {
        const FT_Bitmap *bm = &g_face->glyph->bitmap;
        float k = px / g_ppem;
        uint32_t dw = (uint32_t)ceilf((float)bm->width * k), dh = (uint32_t)ceilf((float)bm->rows * k);
        if (bm->pixel_mode == FT_PIXEL_MODE_BGRA && dw && dh && dw <= 512u && dh <= 512u && bm->pitch > 0) {
            uint8_t *out = malloc((size_t)dw * dh * 4u);
            for (uint32_t y = 0; out && y < dh; y++) {
                float y0 = (float)y / k, y1 = fminf((float)(y + 1) / k, (float)bm->rows);
                for (uint32_t x = 0; x < dw; x++) {
                    float x0 = (float)x / k, x1 = fminf((float)(x + 1) / k, (float)bm->width);
                    float acc[4] = {0}, area = 0.0f;
                    for (uint32_t sy = (uint32_t)y0; (float)sy < y1 && sy < bm->rows; sy++) {
                        float wy = fminf(y1, (float)sy + 1.0f) - fmaxf(y0, (float)sy);
                        for (uint32_t sx = (uint32_t)x0; (float)sx < x1 && sx < bm->width; sx++) {
                            float a = wy * (fminf(x1, (float)sx + 1.0f) - fmaxf(x0, (float)sx));
                            const uint8_t *p = bm->buffer + (size_t)sy * (size_t)bm->pitch + (size_t)sx * 4u;
                            for (int c = 0; c < 4; c++) acc[c] += a * (float)p[c];
                            area += a;
                        }
                    }
                    float full = 1.0f / (k * k);
                    (void)area;
                    uint8_t *d = out + ((size_t)y * dw + x) * 4u;
                    d[0] = (uint8_t)(acc[2] / full + 0.5f); d[1] = (uint8_t)(acc[1] / full + 0.5f);
                    d[2] = (uint8_t)(acc[0] / full + 0.5f); d[3] = (uint8_t)(acc[3] / full + 0.5f);
                }
            }
            if (out) {
                *rgba = out; *w = dw; *h = dh;
                *left = (int)roundf((float)g_face->glyph->bitmap_left * k);
                *top = (int)roundf((float)g_face->glyph->bitmap_top * k);
                ok = true;
            }
        }
    }
    pthread_mutex_unlock(&g_mu);
    return ok;
}

uint32_t ui_dyn_fallback(uint32_t cp, const char **path, int *index) {
    if (cp < 0x20 || cp == 0xFE0F || cp == 0x200D) return UINT32_MAX;
    pthread_mutex_lock(&g_mu);
    uint32_t got = UINT32_MAX;
    if (lib_locked() && g_miss[cp % MISS_CAP] != cp) {
        for (uint32_t i = 0; i < g_dyn_n && got == UINT32_MAX; i++) if (FT_Get_Char_Index(g_dyn[i].ft, cp)) got = i;
        if (got == UINT32_MAX && g_dyn_n < UI_DYN_FALLBACKS) {
            FcPattern *pat = FcPatternCreate();
            FcCharSet *cs = FcCharSetCreate();
            FcCharSetAddChar(cs, cp);
            FcPatternAddCharSet(pat, FC_CHARSET, cs);
            FcPatternAddString(pat, FC_FAMILY, (const FcChar8 *)"sans-serif");
            FcPatternAddBool(pat, FC_SCALABLE, FcTrue);
            FcConfigSubstitute(NULL, pat, FcMatchPattern);
            FcDefaultSubstitute(pat);
            FcResult res = FcResultNoMatch;
            FcPattern *m = FcFontMatch(NULL, pat, &res);
            FcChar8 *file = NULL;
            DynFace *d = &g_dyn[g_dyn_n];
            if (m && FcPatternGetString(m, FC_FILE, 0, &file) == FcResultMatch && strlen((const char *)file) < sizeof(d->path)) {
                d->index = 0;
                (void)FcPatternGetInteger(m, FC_INDEX, 0, &d->index);
                strcpy(d->path, (const char *)file);
                if (FT_New_Face(g_ft, d->path, d->index, &d->ft) == 0) {
                    if (FT_Get_Char_Index(d->ft, cp)) got = g_dyn_n++;
                    else { FT_Done_Face(d->ft); d->ft = NULL; }
                }
            }
            if (m) FcPatternDestroy(m);
            FcCharSetDestroy(cs);
            FcPatternDestroy(pat);
        }
        if (got == UINT32_MAX) g_miss[cp % MISS_CAP] = cp;
    }
    if (got != UINT32_MAX) {
        if (path) *path = g_dyn[got].path;
        if (index) *index = g_dyn[got].index;
    }
    pthread_mutex_unlock(&g_mu);
    return got;
}

float ui_dyn_advance(uint32_t dyn, uint32_t cp, float px) {
    float adv = 0.0f;
    pthread_mutex_lock(&g_mu);
    if (dyn < g_dyn_n) {
        FT_Face f = g_dyn[dyn].ft;
        if (FT_Load_Glyph(f, FT_Get_Char_Index(f, cp), FT_LOAD_NO_SCALE) == 0 && f->units_per_EM)
            adv = (float)f->glyph->advance.x * px / (float)f->units_per_EM;
    }
    pthread_mutex_unlock(&g_mu);
    return adv;
}
#endif
