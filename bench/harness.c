/* Freestanding wrapper around h264bsd for counting PowerPC instructions.
 * No operating system and no I/O: run.py loads it into an emulated 603e. */
#include <stddef.h>
#include "h264bsd_decoder.h"

static unsigned char heap[24 * 1024 * 1024] __attribute__((aligned(32)));
static size_t heap_used;
void *malloc(size_t n) {
    void *p = heap + heap_used;
    n = (n + 31u) & ~(size_t)31u;
    if (heap_used + n > sizeof heap) return NULL;
    heap_used += n;
    return p;
}
void free(void *p) { (void)p; }
void *memset(void *d, int c, size_t n) {
    unsigned char *p = d;
    unsigned w = (unsigned char)c * 0x01010101u;
    while (n && ((size_t)p & 3)) { *p++ = (unsigned char)c; n--; }
    for (; n >= 4; n -= 4, p += 4) *(volatile unsigned *)p = w;
    while (n--) *(volatile unsigned char *)p++ = (unsigned char)c;
    return d;
}
void *memcpy(void *d, const void *s, size_t n) {
    unsigned char *p = d; const unsigned char *q = s;
    if (!(((size_t)p | (size_t)q) & 3))
        for (; n >= 4; n -= 4, p += 4, q += 4) *(volatile unsigned *)p = *(const unsigned *)q;
    while (n--) *(volatile unsigned char *)p++ = *q++;
    return d;
}

static storage_t *dec;
static u32 rgba[800 * 480];

/* Decode until one picture is ready. Returns its address, 0 at the end, 1 on error. */
u8 *decode_next(u8 **pos, u32 *left) {
    u32 used, id, idr, bad;
    if (!dec) { dec = h264bsdAlloc(); if (!dec || h264bsdInit(dec, 1)) return (u8 *)1; }
    while (*left) {
        u32 r = h264bsdDecode(dec, *pos, *left, 0, &used);
        *pos += used; *left -= used;
        if (r == H264BSD_PIC_RDY) {
            u8 *pic = h264bsdNextOutputPicture(dec, &id, &idr, &bad);
            return bad ? (u8 *)1 : pic;
        }
        if (r >= H264BSD_ERROR) return (u8 *)1;
    }
    return 0;
}
u32 *to_rgb(u8 *pic) { h264bsdConvertToRGBA(800, 480, pic, rgba); return rgba; }
