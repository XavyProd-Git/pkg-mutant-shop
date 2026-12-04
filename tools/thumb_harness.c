/* Drives shared/pms_thumb.h on the PC so it can be compared against Pillow.
 *
 * Two modes, because the two halves fail differently:
 *   rgb   <in.png> <out.raw>          the decoder alone - writes "w h\n" then w*h*3 bytes
 *   small <in.png> <out.raw> [px]     decode AND resize, in the same format
 *   jpg   <in.png> <out.jpg> [px] [q] the whole job, exactly as the console runs it
 *
 * And built with THUMB_SWEEP_INC it is another program, tools/test_route_marks_c.py's: a console's own
 * sweep (thumb_worker and thumb_fill_start, lifted whole from its server), asked for by eight threads
 * at once.
 *
 * `small` exists so the encoder can be judged on its own. Comparing our JPEG against a thumbnail
 * Pillow resized itself measures two things at once - our box filter takes whole source pixels and
 * Pillow's weights them fractionally - and the first run of this did exactly that, charging the
 * encoder for a difference the resize had made.
 *
 * The functions are the shipped ones; nothing here is a second implementation. See
 * tools/test_thumb.py, which is the only reason to trust any of it.
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <pthread.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>

#ifndef SHOP_DATA_DIR
#define SHOP_DATA_DIR "/tmp/pms-thumb-harness"
#endif

static void mkparents(const char *path) {
    char tmp[1024];
    snprintf(tmp, sizeof(tmp), "%s", path);
    for (char *p = tmp + 1; *p; p++) {
        if (*p != '/') continue;
        *p = 0;
        mkdir(tmp, 0777);
        *p = '/';
    }
}

#include "../shared/pms_inflate.h"
#include "../shared/pms_thumb.h"

#ifdef THUMB_SWEEP_INC
/* ONE SWEEP AT A TIME. jpeg_write keeps its tables in statics, so two sweeps at once write one
 * another's covers - and a page asks for a screenful of covers on as many connections, each of which
 * asks for a sweep. Every mention of g_thumb_busy in the lifted code waits here before it is the
 * word itself: a test and a set that are two steps leave room between them for all eight askers,
 * and one step has no between, whatever it waits for first. */
#include <dirent.h>
#include <stdarg.h>
#define APPMETA_DIR     SHOP_DATA_DIR "/appmeta"
#define APPMETA_ROOT    APPMETA_DIR
#define THUMB_CACHE_DIR SHOP_DATA_DIR "/thumbs"
#define ASKERS 8
static volatile int busy_word, refuse, asked, sweeps, covers, live, most;
static pthread_barrier_t gate;
static volatile int *busy_at(void) { usleep(3000); return &busy_word; }
static void ilog(const char *fmt, ...) { (void)fmt; }
/* one title's cover: it lasts until every asker of this round has had its answer */
static int thumb_fill_one(const char *tid) {
    (void)tid;
    __sync_fetch_and_add(&covers, 1);
    for (int i = 0; i < 20000 && asked < ASKERS; i++) usleep(1000);    /* 20 s: only a fault gets there */
    return 0;
}
/* a sweep is counted where it is started, and lives until its thread returns: however slow this PC is,
 * no sweep is still to come when an asker has had its answer */
static void *(*sweep_fn)(void *);
static void *sweep_run(void *x) {
    void *r = sweep_fn(x);
    __sync_sub_and_fetch(&live, 1);
    return r;
}
static int sweep_create(pthread_t *t, const pthread_attr_t *a, void *(*fn)(void *), void *x) {
    if (refuse) return EAGAIN;
    sweep_fn = fn;
    __sync_fetch_and_add(&sweeps, 1);
    int now = __sync_add_and_fetch(&live, 1);
    if (now > most) most = now;
    return pthread_create(t, a, sweep_run, x);
}
#define g_thumb_busy (*busy_at())
#define pthread_create sweep_create
#include THUMB_SWEEP_INC
#undef pthread_create
#undef g_thumb_busy

static void *asker(void *arg) {
    (void)arg;
    pthread_barrier_wait(&gate);
    thumb_fill_start();
    __sync_fetch_and_add(&asked, 1);
    return NULL;
}
static int settled(void) {
    for (int i = 0; i < 5000 && (busy_word || live); i++) usleep(1000);
    return !busy_word && !live;
}
int main(void) {
    int bad = 0;
    mkparents(APPMETA_DIR "/CUSA00001/x");
    pthread_barrier_init(&gate, NULL, ASKERS);
    for (int round = 1; round <= 5; round++) {
        pthread_t t[ASKERS];
        asked = 0;
        for (int i = 0; i < ASKERS; i++) pthread_create(&t[i], NULL, asker, NULL);
        for (int i = 0; i < ASKERS; i++) pthread_join(t[i], NULL);
        if (!settled() || sweeps != round || covers != round || most != 1) {
            printf("eight askers at once, round %d: %d sweep(s) so far, %d at once, %d cover(s), busy %d\n", round,
                   sweeps, most, covers, busy_word);
            bad = 1;
            break;
        }
    }
    if (!bad) {
        refuse = 1;                                /* no thread to be had: the claim is given back */
        thumb_fill_start();
        refuse = 0;
        int kept = busy_word, before = sweeps;
        thumb_fill_start();
        if (kept || !settled() || sweeps != before + 1) {
            printf("a sweep that got no thread kept the claim (%d): the next one ran %d time(s)\n", kept,
                   sweeps - before);
            bad = 1;
        }
    }
    if (!bad) printf("%d sweeps, never two at once\n", sweeps);
    return bad;
}
#else
int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: thumb_harness rgb|jpg <in.png> <out> [maxpx] [quality]\n");
        return 2;
    }
    if (!strcmp(argv[1], "rgb") || !strcmp(argv[1], "small")) {
        long n = 0;
        unsigned char *f = thumb_slurp(argv[2], &n);
        if (!f) { fprintf(stderr, "rc=%d\n", THUMB_ERR_OPEN); return 1; }
        png_t p;
        int rc = png_decode(f, n, &p);
        free(f);
        if (rc != THUMB_OK) { free(p.rgb); fprintf(stderr, "rc=%d\n", rc); return 1; }
        int w = p.w, h = p.h;
        unsigned char *use = p.rgb, *small = NULL;
        if (!strcmp(argv[1], "small")) {
            int maxpx = argc > 4 ? atoi(argv[4]) : THUMB_PX;
            if (maxpx > 0 && (p.w > maxpx || p.h > maxpx)) {
                if (p.w >= p.h) { w = maxpx; h = (int)((long)p.h * maxpx / p.w); }
                else            { h = maxpx; w = (int)((long)p.w * maxpx / p.h); }
                if (w < 1) w = 1;
                if (h < 1) h = 1;
                small = thumb_resize(p.rgb, p.w, p.h, w, h);
                if (!small) { free(p.rgb); fprintf(stderr, "rc=%d\n", THUMB_ERR_MEM); return 1; }
                use = small;
            }
        }
        FILE *o = fopen(argv[3], "wb");
        if (!o) { free(small); free(p.rgb); return 1; }
        fprintf(o, "%d %d\n", w, h);
        fwrite(use, 1, (size_t)w * (size_t)h * 3, o);
        fclose(o);
        free(small);
        free(p.rgb);
        printf("%d %d colour=%d depth=%d\n", w, h, p.colour, p.depth);
        return 0;
    }
    int px = argc > 4 ? atoi(argv[4]) : THUMB_PX;
    int q  = argc > 5 ? atoi(argv[5]) : THUMB_QUALITY;
    int rc = thumb_make(argv[2], argv[3], px, q);
    if (rc != THUMB_OK) { fprintf(stderr, "rc=%d\n", rc); return 1; }
    struct stat st;
    stat(argv[3], &st);
    printf("%lld\n", (long long)st.st_size);
    return 0;
}
#endif
