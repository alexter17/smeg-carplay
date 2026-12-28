/* H.264 speed test for a SMEG+ 5.x radio (VxWorks 6.7). Loaded into RAM only.
 *   speedtest()    start in the background, at a priority below the radio's own work
 *   speedresult()  show progress or results
 *   speedstop()    ask it to stop
 * It calls only the seven VxWorks functions below. No files, flash, CAN, network or settings. */
#include <stddef.h>
#include "h264bsd_decoder.h"

extern int taskSpawn(char *, int, int, int, int (*)(), int, int, int, int, int, int, int, int, int, int);
extern unsigned tickGet(void);
extern int sysClkRateGet(void);
extern int taskDelay(int);
extern int printf(const char *, ...);
#undef malloc
#undef free
extern void *malloc(size_t);
extern void free(void *);

#define PRIORITY   250                  /* 255 is the lowest; the radio's tasks use 0-100 */
#define STACK      0x10000
#define POOL       (12u * 1024 * 1024)
#define CLIP_LIMIT 40                   /* seconds per clip */

static const unsigned char clip0[] = {
#embed CLIP0
};
static const unsigned char clip1[] = {
#embed CLIP1
};
static const unsigned char clip2[] = {
#embed CLIP2
};
static const struct { const char *name; const unsigned char *data; unsigned size; } clips[3] = {
    { "still screen", clip0, sizeof clip0 }, { "moving map 1.5M", clip1, sizeof clip1 }, { "moving map 3M", clip2, sizeof clip2 } };
static struct { unsigned frames, ticks, sum, bad; } res[3];
static volatile int state, stop;        /* state: 0 never run, 1 running, 2 finished, 3 stopped early, 4 no memory */
static unsigned char *pool;
static unsigned used, peak;

void *memset(void *d, int c, size_t n);
void *memcpy(void *d, const void *s, size_t n);

/* The decoder allocates here, so everything is returned in one go, even after an error.
 * It expects zeroed memory, which VxWorks does not promise. */
void *st_malloc(size_t n) {
    void *p = pool + used;
    n = (n + 31u) & ~(size_t)31u;
    if (n > POOL - used) return NULL;
    used += n; if (used > peak) peak = used;
    return memset(p, 0, n);
}
void st_free(void *p) { (void)p; }
void *memset(void *d, int c, size_t n) {
    unsigned char *p = d; unsigned w = (unsigned char)c * 0x01010101u;
    while (n && ((size_t)p & 3)) { *(volatile unsigned char *)p++ = (unsigned char)c; n--; }
    for (; n >= 4; n -= 4, p += 4) *(volatile unsigned *)p = w;
    while (n--) *(volatile unsigned char *)p++ = (unsigned char)c;
    return d;
}
void *memcpy(void *d, const void *s, size_t n) {
    unsigned char *p = d; const unsigned char *q = s;
    if (!(((size_t)p | (size_t)q) & 3)) for (; n >= 4; n -= 4, p += 4, q += 4) *(volatile unsigned *)p = *(const unsigned *)q;
    while (n--) *(volatile unsigned char *)p++ = *q++;
    return d;
}

/* One pass over a clip. Timed pass: decode only. Check pass: also add up the pixels. */
static int pass(int k, int check) {
    storage_t *dec; u8 *pos; u32 left = clips[k].size, eaten, id, idr, bad;
    unsigned start, limit = CLIP_LIMIT * sysClkRateGet(), frames = 0, sum = 0;
    used = 0;
    pos = st_malloc(left);              /* the decoder changes its input, so give it a copy */
    if (!pos) return 4;
    memcpy(pos, clips[k].data, left);
    dec = h264bsdAlloc();
    if (!dec || h264bsdInit(dec, 1)) return 4;
    start = tickGet();
    while (left) {
        u32 r = h264bsdDecode(dec, pos, left, 0, &eaten);
        pos += eaten; left -= eaten;
        if (r >= H264BSD_ERROR) { res[k].bad++; break; }
        if (r != H264BSD_PIC_RDY) continue;
        {
            u8 *pic = h264bsdNextOutputPicture(dec, &id, &idr, &bad);
            if (!pic || bad) { res[k].bad++; break; }
            frames++;
            if (check) { unsigned i, *w = (unsigned *)pic; for (i = 0; i < 800 * 480 * 3 / 8; i++) sum = sum * 31 + w[i]; }
            else { res[k].frames = frames; res[k].ticks = tickGet() - start; }
        }
        if (stop || tickGet() - start > limit) return 3;
    }
    if (check) res[k].sum = sum;
    return 2;
}
static int worker() {
    int k, r = 2;
    pool = malloc(POOL);
    if (!pool) { state = 4; return 0; }
    for (k = 0; k < 3 && r == 2; k++) { r = pass(k, 0); if (r == 2) { taskDelay(1); r = pass(k, 1); } taskDelay(1); }
    free(pool); pool = NULL;
    state = r;
    return 0;
}
int speedtest(void) {
    int k;
    if (state == 1) { printf("already running\n"); return 0; }
    for (k = 0; k < 3; k++) res[k].frames = res[k].ticks = res[k].sum = res[k].bad = 0;
    stop = 0; peak = 0; state = 1;
    if (taskSpawn("tSpeedTest", PRIORITY, 0, STACK, worker, 0,0,0,0,0,0,0,0,0,0) == -1) { state = 0; printf("could not start\n"); return 0; }
    printf("started, type speedresult\n");
    return 0;
}
int speedstop(void) { stop = 1; printf("stopping\n"); return 0; }
int speedresult(void) {
    static const char *const names[] = { "not run", "RUNNING", "finished", "stopped early", "not enough memory" };
    unsigned k, hz = sysClkRateGet();
    printf("state: %s, memory used: %u KB\n", names[state], peak / 1024);
    for (k = 0; k < 3; k++) {
        unsigned t = res[k].ticks, x = t ? res[k].frames * hz * 10 / t : 0;
        printf("%s: %u frames, %u ticks at %u Hz, %u.%u fps, check %08x, errors %u\n",
               clips[k].name, res[k].frames, t, hz, x / 10, x % 10, res[k].sum, res[k].bad);
    }
    return 0;
}
