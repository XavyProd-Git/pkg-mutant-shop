/* pms_zplan.h - what is INSIDE an archive, and therefore what installing it means.
 *
 * The same four answers companion/payloads.py's zip_plan() gives, decided by the same rules, so
 * that a console with no PC reaches the same conclusion a PC would. tools/test_archive.py runs
 * both over every real release archive and compares every field; two planners that could drift
 * are only tolerable while something holds them together, and that is the something.
 *
 * THE EMULATORS' OWN FILES ARE NOT OUR BUSINESS. This looks for the one thing that has to be
 * installed - a .pkg, or the app folder with eboot.bin and sce_sys/param.json in it - and stops.
 * An archive inside the app (PS5X360 ships a Kinect-Phone.zip) belongs to the emulator and is
 * copied across untouched, exactly as the release shipped it.
 *
 * A FIFTH ANSWER, ONLY WHEN ASKED (4.0.0): zip_plan_pack() also knows a data pack - one folder
 * that REPLACES a folder on the console (pack_dir) - and zp_pack_place() puts it there under a
 * destination rule. Both are at the end of this file; zip_plan() answers exactly as before.
 *
 * Needs from the host: pms_zip.h, json_str_after(), SHOP_DATA_DIR; the pack lane also mkparents().
 */
#ifndef PMS_ZPLAN_H
#define PMS_ZPLAN_H

/* ---------------- what is inside an archive, and where each part belongs -------------------
 *
 * The same four answers payload_engine.zip_plan() gives on a PC, decided by the same rules, so
 * that an emulator installs the same way whether a companion is running or not. There is a test
 * that runs both over every real release archive and requires identical answers; two planners
 * that could drift are only tolerable while something holds them together.
 *
 *   pkg      the archive carries packages - the installer reads them and decides, as for a game
 *   app      an app folder (eboot.bin with sce_sys/param.json beside it) at any depth, possibly
 *            inside a wrapper directory, possibly with data trees beside it
 *   data     files, but no app and no package: a data drop for something already installed
 *   unknown  nothing recognisable, which is reported rather than guessed at
 *
 * READ FROM THE CENTRAL DIRECTORY, so it costs the same for RetroArch's 752 MB as for Porpoise's
 * 30 MB: names and sizes, nothing inflated. The PC holds every name in a set and tests membership;
 * a payload cannot (60000 names is tens of megabytes), so this walks the directory again for each
 * question instead. The directory is a few KB and there are at most a dozen questions.
 * ------------------------------------------------------------------------------------------- */

#define ZP_MAX_PKGS  8
#define ZP_MAX_DATA  12
#define ZP_MAX_ROOTS 8

typedef struct {
    int       ok;
    char      kind[8];                      /* pkg | app | data | "" */
    char      why[200];
    char      app_root[400];
    char      tid[20];
    int       n_pkgs;
    char      pkgs[ZP_MAX_PKGS][400];
    int       n_data;
    char      data_roots[ZP_MAX_DATA][400];
    long long entries;
    char      unsafe[400];                  /* the first name that wanted out of the folder */
} zplan_t;

/* ---- the little walkers, one question each ---- */

typedef struct {
    zplan_t *p;
    /* question 1: count, safety, packages */
    /* question 2: directories that hold an eboot.bin */
    char   roots[ZP_MAX_ROOTS][400];
    int    n_roots;
    /* question 3: does one exact name exist */
    const char *want;
    int    found;
    /* question 4: top-level names under a prefix */
    const char *pre;
    size_t prelen;
    const char *skip;
} zp_ctx_t;

static int zp_scan(const zip_ent_t *e, void *vp) {
    zp_ctx_t *c = (zp_ctx_t *)vp;
    zplan_t *p = c->p;
    p->entries++;
    char nm[600];
    snprintf(nm, sizeof(nm), "%s", e->name);
    if (!zip_name_ok(nm)) {
        if (!p->unsafe[0]) snprintf(p->unsafe, sizeof(p->unsafe), "%.*s",
                                    (int)sizeof(p->unsafe) - 1, e->name);
        return 0;
    }
    /* TOO LONG TO RECORD IS TOO LONG TO ACT ON. The fields in zplan_t are 400 bytes and a ZIP
       name may be 600, so a longer one would be silently TRUNCATED into them - and a truncated
       path is not a shorter path, it is a different one, pointing somewhere nobody chose. Refused
       as unsafe instead, which is the same answer this gives a name trying to escape the folder.
       Measured: the longest name in all six real release archives is 136 characters. */
    if (strlen(nm) >= sizeof(p->app_root) - 1) {
        if (!p->unsafe[0]) snprintf(p->unsafe, sizeof(p->unsafe), "%.*s",
                                    (int)sizeof(p->unsafe) - 1, e->name);
        return 0;
    }
    if (e->is_dir) return 0;
    size_t n = strlen(nm);
    /* A PACKAGE WINS: it is the lane with the fewest unknowns. */
    if (n > 4 && !strcasecmp(nm + n - 4, ".pkg") && p->n_pkgs < ZP_MAX_PKGS)
        snprintf(p->pkgs[p->n_pkgs++], sizeof(p->pkgs[0]), "%s", nm);
    /* An app folder announces itself with an eboot.bin. */
    if (n > 10 && !strcmp(nm + n - 10, "/eboot.bin") && c->n_roots < ZP_MAX_ROOTS) {
        size_t dl = n - 10;
        if (dl < sizeof(c->roots[0])) {
            memcpy(c->roots[c->n_roots], nm, dl);
            c->roots[c->n_roots][dl] = 0;
            c->n_roots++;
        }
    }
    return 0;
}

static int zp_exists(const zip_ent_t *e, void *vp) {
    zp_ctx_t *c = (zp_ctx_t *)vp;
    char nm[600];
    snprintf(nm, sizeof(nm), "%s", e->name);
    for (char *q = nm; *q; q++) if (*q == '\\') *q = '/';
    if (!strcmp(nm, c->want)) { c->found = 1; return 1; }
    return 0;
}

static int zp_tops(const zip_ent_t *e, void *vp) {
    zp_ctx_t *c = (zp_ctx_t *)vp;
    zplan_t *p = c->p;
    char nm[600];
    snprintf(nm, sizeof(nm), "%s", e->name);
    for (char *q = nm; *q; q++) if (*q == '\\') *q = '/';
    if (e->is_dir) return 0;
    if (c->prelen && strncmp(nm, c->pre, c->prelen)) return 0;
    const char *rest = nm + c->prelen;
    const char *slash = strchr(rest, '/');
    if (!slash) return 0;                                  /* a loose file, not a tree */
    char top[400];
    size_t tl = (size_t)(slash - rest);
    if (tl == 0 || tl >= sizeof(top) - c->prelen - 1) return 0;
    snprintf(top, sizeof(top), "%.*s%.*s", (int)c->prelen, c->pre, (int)tl, rest);
    if (c->skip && !strcmp(top, c->skip)) return 0;
    for (int i = 0; i < p->n_data; i++) if (!strcmp(p->data_roots[i], top)) return 0;
    if (p->n_data < ZP_MAX_DATA) snprintf(p->data_roots[p->n_data++], sizeof(p->data_roots[0]), "%s", top);
    return 0;
}

static int zp_has(int fd, long long fsize, const char *name) {
    zp_ctx_t c;
    memset(&c, 0, sizeof(c));
    c.want = name;
    zip_walk(fd, fsize, zp_exists, &c);
    return c.found;
}

/* Read one small member into a caller buffer. Used for sce_sys/param.json, which is where the
   title id lives when the folder is not named after it. */
static int zp_read_member(int fd, long long fsize, const char *name, char *out, size_t outsz) {
    zip_ent_t want;
    int got = 0;
    memset(&want, 0, sizeof(want));
    /* Walked here rather than through zip_walk, because this wants the entry itself and the
       callback can only report. The directory is a few KB, so a second pass costs nothing. */
    long long off = 0, count = 0;
    if (zip_find_dir(fd, fsize, &off, &count)) return 0;
    for (long long i = 0; i < count; i++) {
        unsigned char h[46];
        if (!zip_pread(fd, h, sizeof(h), off)) return 0;
        if (!(h[0] == 0x50 && h[1] == 0x4B && h[2] == 0x01 && h[3] == 0x02)) return 0;
        unsigned nlen = zl16(h + 28), elen = zl16(h + 30), clen = zl16(h + 32);
        char nm[600];
        if (nlen && nlen < sizeof(nm) && zip_pread(fd, nm, nlen, off + 46)) {
            nm[nlen] = 0;
            for (char *p2 = nm; *p2; p2++) if (*p2 == '\\') *p2 = '/';
            if (!strcmp(nm, name)) {
                want.method = zl16(h + 10);
                want.crc    = zl32(h + 16);
                want.comp   = (long long)zl32(h + 20);
                want.uncomp = (long long)zl32(h + 24);
                want.lho    = (long long)zl32(h + 42);
                snprintf(want.name, sizeof(want.name), "%s", nm);
                got = 1;
                break;
            }
        }
        off += 46 + nlen + elen + clen;
        if (off >= fsize) break;
    }
    if (!got || want.uncomp <= 0 || want.uncomp > (long long)outsz - 1) return 0;
    char tmp[700];
    snprintf(tmp, sizeof(tmp), "%s/.zp-member", SHOP_DATA_DIR);
    if (zip_extract_one(fd, &want, tmp) != 0) return 0;
    int f = open(tmp, O_RDONLY);
    if (f < 0) { unlink(tmp); return 0; }
    ssize_t r = read(f, out, outsz - 1);
    close(f);
    unlink(tmp);
    if (r <= 0) return 0;
    out[r] = 0;
    return 1;
}

static int zp_tid_shape(const char *s) {
    /* PPSA / CUSA / PLAS / NPXS followed by four or five digits, which is what a PS4 or PS5
       title id looks like and what the folder is usually named. */
    size_t n = strlen(s);
    if (n < 8 || n > 9) return 0;
    if (strncasecmp(s, "PPSA", 4) && strncasecmp(s, "CUSA", 4) &&
        strncasecmp(s, "PLAS", 4) && strncasecmp(s, "NPXS", 4)) return 0;
    for (size_t i = 4; i < n; i++) if (s[i] < '0' || s[i] > '9') return 0;
    return 1;
}

static int zip_plan(int fd, long long fsize, zplan_t *p) {
    memset(p, 0, sizeof(*p));
    zp_ctx_t c;
    memset(&c, 0, sizeof(c));
    c.p = p;
    int rc = zip_walk(fd, fsize, zp_scan, &c);
    if (rc) { snprintf(p->why, sizeof(p->why), "the archive could not be read"); return rc; }
    if (p->unsafe[0]) {
        snprintf(p->why, sizeof(p->why), "it wants to write outside the folder");
        return 0;
    }
    if (p->n_pkgs) {
        p->ok = 1;
        snprintf(p->kind, sizeof(p->kind), "pkg");
        return 0;
    }
    /* An app folder: eboot.bin with sce_sys/param.json beside it, and failing that eboot.bin
       alone - a missing param.json only costs us the title, not the install. */
    int chosen = -1;
    for (int i = 0; i < c.n_roots && chosen < 0; i++) {
        char probe[600];
        snprintf(probe, sizeof(probe), "%s/sce_sys/param.json", c.roots[i]);
        if (zp_has(fd, fsize, probe)) chosen = i;
    }
    if (chosen < 0 && c.n_roots) chosen = 0;
    if (chosen >= 0) {
        snprintf(p->app_root, sizeof(p->app_root), "%s", c.roots[chosen]);
        const char *base = strrchr(p->app_root, '/');
        base = base ? base + 1 : p->app_root;
        if (zp_tid_shape(base)) {
            snprintf(p->tid, sizeof(p->tid), "%s", base);
            for (char *q = p->tid; *q; q++) if (*q >= 'a' && *q <= 'z') *q -= 32;
        } else {
            char pj[4096], probe[600], tid[64];
            snprintf(probe, sizeof(probe), "%s/sce_sys/param.json", p->app_root);
            if (zp_read_member(fd, fsize, probe, pj, sizeof(pj)) &&
                json_str_after(pj, "titleId", tid, sizeof(tid))) {
                snprintf(p->tid, sizeof(p->tid), "%s", tid);
                for (char *q = p->tid; *q; q++) if (*q >= 'a' && *q <= 'z') *q -= 32;
            }
        }
        /* WHAT ELSE TRAVELLED WITH IT. PS5SX2 ships PCSX2/ beside PPSA99203/ inside one wrapper
           directory; those are the console's data, not part of the app, and copying them into
           the app folder would put PCSX2/ inside the mounted title. */
        char wrap[400];
        snprintf(wrap, sizeof(wrap), "%s", p->app_root);
        char *sl = strrchr(wrap, '/');
        char pre[402];
        if (sl) { *sl = 0; snprintf(pre, sizeof(pre), "%s/", wrap); }
        else      pre[0] = 0;
        c.pre = pre;
        c.prelen = strlen(pre);
        c.skip = p->app_root;
        zip_walk(fd, fsize, zp_tops, &c);
        p->ok = 1;
        snprintf(p->kind, sizeof(p->kind), "app");
        return 0;
    }
    if (p->entries > 0) {
        p->ok = 1;
        snprintf(p->kind, sizeof(p->kind), "data");
        /* Every top-level tree, since there is no app to sit beside. */
        c.pre = "";
        c.prelen = 0;
        c.skip = NULL;
        zip_walk(fd, fsize, zp_tops, &c);
        return 0;
    }
    snprintf(p->why, sizeof(p->why), "there is nothing in it");
    return 0;
}

/* ================ 4.0.0: A DATA PACK THAT REPLACES ITS FOLDER (pack_dir) ===================
 *
 * WHAT A PACK IS. A catalogue entry's `pack_dir` maps the ONE folder at the top of its archive to
 * the console folder that folder replaces - SwitchLauncher's {"switch-ui":
 * "/data/prosperoeden/launchers/switch-ui"}: a launcher for the ProsperoEden emulator, no app and
 * no package. The host hands the map over in the shape the page already sends data_dirs in:
 * "KEY:/data/path[,KEY:/data/path...]".
 *
 * zip_plan_pack() answers kind "pack" when - and only when - zip_plan() answers `data` (no name
 * that wants out of the folder, no package, no app), every entry lies under ONE top folder T (no
 * loose file at the top, no second folder), at least one entry is a file, and T is a key of the
 * map. Every other archive keeps zip_plan()'s 3.99.5 answer field for field; with an empty map
 * the two are the same call. zip_plan() itself is not changed by any of this.
 *
 * A PACK IS THE ONE THING HERE THAT DELETES. An install MERGES into an app folder (pms_install.h:
 * emulators keep the owner's games and settings in there); a pack REPLACES its folder, so the
 * files a new pack no longer ships are removed. That is only safe in a folder nothing else lives
 * in, so the destination is held to a rule, zp_pack_dest_rule() - the first
 * check that fails is the answer:
 *   bad-key    the key is one folder name: 1-95 bytes, not "." or "..", none of / \ : , and no
 *              byte below 0x20
 *   not-data   the destination starts "/data/"
 *   dotdot     it holds no ".." anywhere
 *   bad-path   shorter than 400 bytes, no empty component (no "//", no trailing "/"), no "."
 *              component, no backslash, no byte below 0x20
 *   shallow    at least FOUR components (/data/prosperoeden/launchers/switch-ui), so it can never
 *              be /data/<x> - an emulator's whole data root, its games and settings - nor
 *              /data/<x>/<y>, which is where app folders live (/data/homebrew/<TITLEID>)
 *   not-key    its last component IS the key (the zip's top folder name)
 *   protected  it is none of `protect`'s folders and holds none of them: "/path,/path" or
 *              "NAME:/path" pairs - the entries' app roots and data roots, whatever the host knows
 * The PC (payloads.zip_plan) and the catalogue generator apply the same rule; tools/test_archive.py
 * pins this one.
 *
 * AND ON THE CONSOLE, AT PLACE TIME, zp_pack_place() refuses with nothing written when:
 *   no-app     /data/<x>, the destination's first folder under /data (the app's data root), is not
 *              there: the app this pack belongs to is not installed
 *   protected  the destination, or any folder above it from /data/<x> down, holds eboot.bin or
 *              sce_sys/param.json - it is (inside) an app folder, which is only ever merged into
 *   not-dir    the destination, or a folder above it BELOW /data/<x>, exists and is not a folder (a
 *              symbolic link is not one: what it points at is somebody else's). /data/<x> itself may
 *              be a link: an app's folder may live on another drive
 * and, from the archive's names, read before anything is written: not-pack (a name outside the
 * top folder, the staging folder's own name, a "." component, more than ZP_PACK_DEPTH folders
 * deep), unsafe, too-long (a path past ZP_PACK_PATH_MAX).
 * Then the whole new tree is extracted, CRC-checked, into <dest>/.pms-pack-new (a pack that ships a
 * file under the ".part" name another one is extracted through is not-pack here). Only when every
 * file and folder of it has landed is the old pack touched: what the new pack does not ship is
 * removed (links are removed, never followed), each new file is renamed into place - the replace
 * tried first, then unlink and rename again, because rename() onto an existing file is not
 * dependable on these consoles - and the staging folder goes. A failure before that point removes
 * the staging folder and every EMPTY folder this run made (a first install's), and leaves the old
 * pack exactly as it was. Nothing outside <dest> is written; its parent folders are made only when
 * absent, under an /data/<x> that already exists. A link inside the old pack that could not be
 * removed is not walked through either: where the new pack has a folder there, what belongs in it
 * is not placed, and the answer is commit.
 *
 * THE VERSION MOVES LAST. <dest>/manifest.json is where zp_pack_version() reads the installed
 * version, so it is moved by itself, after every other file landed, every folder was made and every
 * old file went. A placement that failed or was cut off part-way therefore still reads as the old
 * version (or as none), and the update is offered again: the same pack, placed once more, finishes
 * it. That last move asks nothing of the archive: once it has happened, the answer is ok.
 *
 * ONE AT A TIME, AND NEVER BESIDE ANOTHER EXTRACTION. pms_zip.h's copy buffers and pms_inflate.h's
 * window are statics, so the host runs this on the lane its archive job runs on, never alongside
 * archive_install(); a second zp_pack_place() while one runs answers busy. The caller's zplan_t
 * for zip_plan_pack() should be a static too (it is about 13 KB - see archive_install).
 *
 * THE STACK: no function below holds more than about 1.3 KB; the paths live in one static work
 * area. tools/test_archive.py builds these with -Wframe-larger-than=4096 and fails on any frame of
 * this section over it (zip_find_dir's 66 KB, which predates this, is the gate's own control).
 *
 * Needs from the host, besides the above: lstat, opendir/readdir/closedir, rmdir, rename, unlink,
 * malloc/realloc/free. ZP_FS_ROOT is "" on a console; tools/archive_harness.c points it at a test
 * folder so "/data/..." can be exercised on a PC.
 * ------------------------------------------------------------------------------------------- */
#define PMS_ZPLAN_PACK 1

#ifndef ZP_FS_ROOT
#define ZP_FS_ROOT ""
#endif

#define ZP_PACK_OK           0
#define ZP_PACK_BAD_KEY    -30      /* the map's key is not one folder name */
#define ZP_PACK_NOT_DATA   -31      /* the destination does not start /data/ */
#define ZP_PACK_DOTDOT     -32      /* the destination holds ".." */
#define ZP_PACK_BAD_PATH   -33      /* an empty or "." component, a backslash, a control byte, too long */
#define ZP_PACK_SHALLOW    -34      /* fewer than four components */
#define ZP_PACK_NOT_KEY    -35      /* its last component is not the zip's top folder */
#define ZP_PACK_PROTECTED  -36      /* an app or data root (or holds one), or (inside) an app folder */
#define ZP_PACK_NOT_PACK   -37      /* the archive is not a pack for this map */
#define ZP_PACK_UNSAFE     -38      /* a name in the archive wants out of its folder */
#define ZP_PACK_NO_APP     -39      /* /data/<x> is not there: its app is not installed */
#define ZP_PACK_NOT_DIR    -40      /* the destination, or a folder above it, is a file or a link */
#define ZP_PACK_BUSY       -41      /* another pack is being placed */
#define ZP_PACK_READ       -42      /* the archive is not there or would not read */
#define ZP_PACK_WRITE      -43      /* the new tree would not extract: the old pack is untouched */
#define ZP_PACK_TOO_LONG   -44      /* a name in the pack is too long for the console's paths */
#define ZP_PACK_PRUNE      -45      /* an old file could not be removed (the new ones are in place, but
                                       for manifest.json: the old version is still the one read) */
#define ZP_PACK_COMMIT     -46      /* a new file or folder could not be put in place: part old, part new */

#define ZP_PACK_KEY_MAX    96
#define ZP_PACK_DEST_MAX   400
#define ZP_PACK_STAGE      ".pms-pack-new"
#define ZP_PACK_DEPTH      48
/* zip_extract_one() writes "<path>.part" through an 800-byte buffer: a longer path would be cut,
   and a cut path is a different path. */
#define ZP_PACK_PATH_MAX   790

typedef struct {
    int       is_pack;              /* the archive is a pack for one of the map's keys */
    int       err;                  /* ZP_PACK_OK or the refusal */
    int       ok;                   /* zp_pack_place(): placed */
    int       zrc;                  /* the pms_zip.h code behind a READ / WRITE, else 0 */
    char      top[ZP_PACK_KEY_MAX]; /* the zip's one top folder: the map's key */
    char      dest[ZP_PACK_DEST_MAX];
    char      why[260];             /* a sentence, when err != 0 */
    long long files;                /* plan: files the pack ships; place: files written */
    long long bytes;
    long long removed;              /* place: old files and folders that went */
} zpack_t;

static inline const char *zp_pack_code_name(int code) {
    switch (code) {
    case ZP_PACK_OK:        return "ok";
    case ZP_PACK_BAD_KEY:   return "bad-key";
    case ZP_PACK_NOT_DATA:  return "not-data";
    case ZP_PACK_DOTDOT:    return "dotdot";
    case ZP_PACK_BAD_PATH:  return "bad-path";
    case ZP_PACK_SHALLOW:   return "shallow";
    case ZP_PACK_NOT_KEY:   return "not-key";
    case ZP_PACK_PROTECTED: return "protected";
    case ZP_PACK_NOT_PACK:  return "not-pack";
    case ZP_PACK_UNSAFE:    return "unsafe";
    case ZP_PACK_NO_APP:    return "no-app";
    case ZP_PACK_NOT_DIR:   return "not-dir";
    case ZP_PACK_BUSY:      return "busy";
    case ZP_PACK_READ:      return "read";
    case ZP_PACK_WRITE:     return "write";
    case ZP_PACK_TOO_LONG:  return "too-long";
    case ZP_PACK_PRUNE:     return "prune";
    case ZP_PACK_COMMIT:    return "commit";
    }
    return "unknown";
}

/* What happened and what to do - never a code, never a path (a television shows these). */
static inline const char *zp_pack_why(int code) {
    switch (code) {
    case ZP_PACK_OK:        return "";
    case ZP_PACK_BAD_KEY: case ZP_PACK_NOT_DATA: case ZP_PACK_DOTDOT: case ZP_PACK_BAD_PATH:
    case ZP_PACK_SHALLOW: case ZP_PACK_NOT_KEY: case ZP_PACK_PROTECTED:
        return "Nothing was changed: the folder this pack would replace could hold other files. "
               "Update the shop, then try again.";
    case ZP_PACK_NOT_PACK:
        return "Nothing was changed: this download is not shaped like this item's pack. Check for "
               "a newer release, then try again.";
    case ZP_PACK_UNSAFE:
        return "Nothing was changed: this pack tries to write outside its own folder, so it was "
               "not used.";
    case ZP_PACK_NO_APP:
        return "The app this pack belongs to is not installed on this console. Install it first, "
               "then update again.";
    case ZP_PACK_NOT_DIR:
        return "Nothing was changed: this pack's folder, or one it is in, is a file or a link. Put an "
               "ordinary folder in its place, then update again.";
    case ZP_PACK_BUSY:
        return "Another pack is being put in place right now. Try again in a moment.";
    case ZP_PACK_READ:
        return "That download could not be opened on the console. Get it again.";
    case ZP_PACK_WRITE:
        return "The new pack could not be unpacked - the console may be out of room - so the old "
               "one was kept as it was.";
    case ZP_PACK_TOO_LONG:
        return "Nothing was changed: a file name in this pack is too long for the console. Check "
               "for a newer release.";
    case ZP_PACK_PRUNE:
        return "The new pack is in place, but some of the old one's files could not be removed. "
               "Update again to finish.";
    case ZP_PACK_COMMIT:
        return "The pack was only partly replaced. Update again to finish.";
    }
    return "The pack could not be put in place. Update again.";
}

/* The map's path for `key`. -1 when the key is not in the map; otherwise the length of its path,
   copied into dst only when it fits (dst is "" when it does not - a cut path is another path). */
static inline long zp_pack_spec_dest(const char *spec, const char *key, char *dst, size_t dsz) {
    if (dsz) dst[0] = 0;
    if (!spec || !key || !*key) return -1;
    size_t kl = strlen(key);
    const char *p = spec;
    while (*p) {
        const char *comma = strchr(p, ',');
        const char *end = comma ? comma : p + strlen(p);
        const char *colon = NULL;
        for (const char *q = p; q < end; q++) if (*q == ':') { colon = q; break; }
        if (colon && (size_t)(colon - p) == kl && !strncmp(p, key, kl)) {
            size_t vl = (size_t)(end - colon - 1);
            if (vl < dsz) { memcpy(dst, colon + 1, vl); dst[vl] = 0; }
            return (long)vl;
        }
        if (!comma) break;
        p = comma + 1;
    }
    return -1;
}

static inline int zp_pack_key_ok(const char *key) {
    if (!key || !key[0]) return 0;
    size_t n = strlen(key);
    if (n >= ZP_PACK_KEY_MAX) return 0;
    if (!strcmp(key, ".") || !strcmp(key, "..")) return 0;
    for (const char *s = key; *s; s++)
        if (*s == '/' || *s == '\\' || *s == ':' || *s == ',' || (unsigned char)*s < 0x20) return 0;
    return 1;
}

/* 1 when `dest` IS one of protect's folders or HOLDS one (replacing it would wipe that one too).
   Inside one is allowed: that is switch-ui inside ProsperoEden's data root. */
static inline int zp_pack_protected(const char *dest, const char *protect) {
    if (!dest || !protect) return 0;
    size_t dl = strlen(dest);
    const char *p = protect;
    while (*p) {
        const char *comma = strchr(p, ',');
        const char *end = comma ? comma : p + strlen(p);
        const char *path = p;
        if (*path != '/') {
            const char *c = NULL;
            for (const char *q = p; q < end; q++) if (*q == ':') { c = q; break; }
            path = c ? c + 1 : end;
        }
        size_t pl = (size_t)(end - path);
        /* the same folder, or one inside it ("/data/x/" - a trailing "/" - is one of those) */
        if (pl && path[0] == '/' && pl >= dl && !strncmp(path, dest, dl) &&
            (pl == dl || path[dl] == '/'))
            return 1;
        if (!comma) break;
        p = comma + 1;
    }
    return 0;
}

/* The destination rule. ZP_PACK_OK, or the first rule `dest` breaks for the zip's top folder
   `key` (the order of the header comment). */
static inline int zp_pack_dest_rule(const char *key, const char *dest, const char *protect) {
    if (!zp_pack_key_ok(key)) return ZP_PACK_BAD_KEY;
    if (!dest || strncmp(dest, "/data/", 6)) return ZP_PACK_NOT_DATA;
    if (strstr(dest, "..")) return ZP_PACK_DOTDOT;
    if (strlen(dest) >= ZP_PACK_DEST_MAX) return ZP_PACK_BAD_PATH;
    for (const char *s = dest; *s; s++)
        if (*s == '\\' || (unsigned char)*s < 0x20) return ZP_PACK_BAD_PATH;
    int comps = 0;
    const char *last = dest + 1;
    for (const char *s = dest + 1; ; ) {
        const char *e = strchr(s, '/');
        size_t cl = e ? (size_t)(e - s) : strlen(s);
        if (cl == 0) return ZP_PACK_BAD_PATH;                 /* "//", or a trailing "/" */
        if (cl == 1 && s[0] == '.') return ZP_PACK_BAD_PATH;
        comps++;
        last = s;
        if (!e) break;
        s = e + 1;
    }
    if (comps < 4) return ZP_PACK_SHALLOW;
    if (strcmp(last, key)) return ZP_PACK_NOT_KEY;
    if (zp_pack_protected(dest, protect)) return ZP_PACK_PROTECTED;
    return ZP_PACK_OK;
}

/* ---- is the archive one top folder? ---- */
typedef struct {
    char      top[ZP_PACK_KEY_MAX];
    int       ntop;                 /* 0 none yet, 1 exactly one, 2 more than one (or unusable) */
    int       loose;                /* a file at the top, in no folder */
    long long files, bytes;
} zp_top1_t;

static inline int zp_top1(const zip_ent_t *e, void *vp) {
    zp_top1_t *t = (zp_top1_t *)vp;
    char nm[600];
    snprintf(nm, sizeof(nm), "%s", e->name);
    for (char *q = nm; *q; q++) if (*q == '\\') *q = '/';
    const char *sl = strchr(nm, '/');
    if (!sl) { t->loose = 1; return 0; }
    size_t tl = (size_t)(sl - nm);
    if (tl == 0 || tl >= sizeof(t->top)) { t->ntop = 2; return 0; }
    if (!t->ntop) {
        memcpy(t->top, nm, tl);
        t->top[tl] = 0;
        t->ntop = 1;
    } else if (strlen(t->top) != tl || strncmp(t->top, nm, tl)) {
        t->ntop = 2;
    }
    if (!e->is_dir) {
        t->files++;
        t->bytes += e->uncomp > 0 ? e->uncomp : 0;
    }
    return 0;
}

/* zip_plan(), and then: is this archive a pack for one of `spec`'s keys? Returns zip_plan()'s rc.
   *p is zip_plan()'s answer unless the archive is a pack: then p->kind is "pack" (data_roots stay
   zip_plan()'s, [T]), k->is_pack is 1 with k->top, k->dest, k->files and k->bytes, and the
   destination rule decides - a refusal sets p->ok 0, p->why and k->why to the sentence and
   k->err to the code. */
static inline int zip_plan_pack(int fd, long long fsize, const char *spec, const char *protect,
                                zplan_t *p, zpack_t *k) {
    memset(k, 0, sizeof(*k));
    int rc = zip_plan(fd, fsize, p);
    if (rc || !spec || !spec[0] || !p->ok || strcmp(p->kind, "data")) return rc;
    zp_top1_t t;
    memset(&t, 0, sizeof(t));
    if (zip_walk(fd, fsize, zp_top1, &t) != ZIP_OK) return rc;
    if (t.ntop != 1 || t.loose || t.files < 1) return rc;
    char dest[ZP_PACK_DEST_MAX];
    long dl = zp_pack_spec_dest(spec, t.top, dest, sizeof(dest));
    if (dl < 0) return rc;
    k->is_pack = 1;
    snprintf(k->top, sizeof(k->top), "%s", t.top);
    snprintf(k->dest, sizeof(k->dest), "%s", dest);
    k->files = t.files;
    k->bytes = t.bytes;
    snprintf(p->kind, sizeof(p->kind), "pack");
    k->err = dl >= (long)sizeof(dest) ? ZP_PACK_BAD_PATH : zp_pack_dest_rule(t.top, dest, protect);
    if (k->err) {
        p->ok = 0;
        snprintf(p->why, sizeof(p->why), "%s", zp_pack_why(k->err));
        snprintf(k->why, sizeof(k->why), "%s", zp_pack_why(k->err));
    }
    return rc;
}

/* ---- placing it ---- */
typedef struct {
    int         fd;
    const char *top;
    size_t      tlen;
    char        phys[1100];         /* ZP_FS_ROOT + dest */
    char        stage[1100];        /* phys + "/" ZP_PACK_STAGE */
    char        a[1100];            /* work paths, extended and restored in place */
    char        b[1100];
    zpack_t    *out;
    void      (*prog)(long long, long long);
    long long   total, done, junk;
    int         rc;
    int         ver;                /* the pack ships manifest.json: step 4 moves it */
} zp_place_t;

/* The names in one folder, read whole before anything in it is removed: removing entries while
   readdir walks the same folder is not something every file system promises to survive.
   NUL-separated in a malloc'ed buffer (free it); NULL when the folder would not open. */
static inline char *zp_list_dir(const char *dir, size_t *n_out) {
    *n_out = 0;
    DIR *d = opendir(dir);
    if (!d) return NULL;
    size_t cap = 2048, len = 0;
    char *buf = (char *)malloc(cap);
    if (!buf) { closedir(d); return NULL; }
    struct dirent *de;
    while ((de = readdir(d)) != NULL) {
        const char *nm = de->d_name;
        if (!strcmp(nm, ".") || !strcmp(nm, "..")) continue;
        size_t l = strlen(nm) + 1;
        if (len + l > cap) {
            size_t nc = cap * 2;
            while (len + l > nc) nc *= 2;
            char *nb = (char *)realloc(buf, nc);
            if (!nb) { free(buf); closedir(d); return NULL; }
            buf = nb;
            cap = nc;
        }
        memcpy(buf + len, nm, l);
        len += l;
    }
    closedir(d);
    *n_out = len;
    return buf;
}

/* Remove `path` (psz bytes of buffer) and everything under it, never following a link. The buffer
   is extended and given back unchanged. 0, or -1 when anything stayed. */
static inline int zp_rm_tree(char *path, size_t psz, int depth, long long *removed) {
    struct stat st;
    if (lstat(path, &st) != 0) return errno == ENOENT ? 0 : -1;
    if (!S_ISDIR(st.st_mode)) {
        if (unlink(path) != 0) return -1;
        (*removed)++;
        return 0;
    }
    if (depth > ZP_PACK_DEPTH) return -1;
    size_t n = 0;
    char *names = zp_list_dir(path, &n);
    if (!names) return -1;
    size_t pl = strlen(path);
    int bad = 0;
    for (size_t i = 0; i < n; ) {
        const char *nm = names + i;
        size_t l = strlen(nm);
        i += l + 1;
        if (pl + 1 + l >= psz) { bad = 1; continue; }
        path[pl] = '/';
        memcpy(path + pl + 1, nm, l + 1);
        if (zp_rm_tree(path, psz, depth + 1, removed)) bad = 1;
        path[pl] = 0;
    }
    free(names);
    if (rmdir(path) != 0) return -1;
    (*removed)++;
    return bad ? -1 : 0;
}

/* The name below the zip's top folder, or NULL for the top folder's own entry (*bad 0) or for a
   name that should not be here (*bad the code). The archive was planned as one top folder with no
   unsafe name, so every entry is under it - this only says so again. */
static inline const char *zp_pack_rel(const zp_place_t *w, char *nm, size_t nsz, const zip_ent_t *e,
                                      int *bad) {
    *bad = 0;
    snprintf(nm, nsz, "%s", e->name);
    if (!zip_name_ok(nm)) { *bad = ZP_PACK_UNSAFE; return NULL; }
    if (strncmp(nm, w->top, w->tlen) || nm[w->tlen] != '/') { *bad = ZP_PACK_NOT_PACK; return NULL; }
    const char *rel = nm + w->tlen + 1;
    while (*rel == '/') rel++;
    return *rel ? rel : NULL;
}

/* 1 when no component of `rel` is "." - "./x" IS x on the disk, so such a name would pass for another
   one, the staging folder's included - and it is no more folders deep than the walks that remove a
   tree go: a deeper staging folder could never be removed again. */
static inline int zp_pack_rel_ok(const char *rel) {
    int depth = 0;
    for (const char *s = rel; *s; ) {
        const char *e = strchr(s, '/');
        size_t cl = e ? (size_t)(e - s) : strlen(s);
        if (cl == 1 && s[0] == '.') return 0;
        if (!e) break;
        if (cl && ++depth > ZP_PACK_DEPTH) return 0;
        s = e + 1;
    }
    return 1;
}

/* Step 0: every name, BEFORE anything is written - so a pack refused for its shape leaves no
   folder behind, not even on a first install: under the top folder, not the staging folder's name,
   no "." and not too deep, and short enough for the longest path it will take (<stage>/<rel>). */
static inline int zp_pack_check_cb(const zip_ent_t *e, void *vp) {
    zp_place_t *w = (zp_place_t *)vp;
    char nm[600];
    int bad = 0;
    const char *rel = zp_pack_rel(w, nm, sizeof(nm), e, &bad);
    if (bad) { w->rc = bad; return 1; }
    if (!rel) return 0;
    size_t sl = strlen(ZP_PACK_STAGE);
    if (!strncmp(rel, ZP_PACK_STAGE, sl) && (rel[sl] == 0 || rel[sl] == '/')) {
        w->rc = ZP_PACK_NOT_PACK;                    /* the staging folder's name is ours */
        return 1;
    }
    if (!zp_pack_rel_ok(rel)) {
        w->rc = ZP_PACK_NOT_PACK;
        return 1;
    }
    if (strlen(w->stage) + 1 + strlen(rel) >= ZP_PACK_PATH_MAX) {
        w->rc = ZP_PACK_TOO_LONG;
        return 1;
    }
    return 0;
}

/* Step 1: every entry into the staging folder (step 0 has seen every name). */
static inline int zp_pack_stage_cb(const zip_ent_t *e, void *vp) {
    zp_place_t *w = (zp_place_t *)vp;
    char nm[600];
    int bad = 0;
    const char *rel = zp_pack_rel(w, nm, sizeof(nm), e, &bad);
    if (bad) { w->rc = bad; return 1; }
    if (!rel) return 0;
    if (snprintf(w->a, sizeof(w->a), "%s/%s", w->stage, rel) >= ZP_PACK_PATH_MAX) {
        w->rc = ZP_PACK_TOO_LONG;
        return 1;
    }
    struct stat st;
    if (e->is_dir) {
        mkparents(w->a);
        mkdir(w->a, 0777);
        if (lstat(w->a, &st) == 0 && S_ISDIR(st.st_mode)) return 0;
        w->rc = ZP_PACK_WRITE;                       /* no room for it, or a file of the pack has its name */
        return 1;
    }
    /* zip_extract_one() writes "<path>.part" first. Nothing but the pack itself puts a name there, so
       one that is there already is a file it ships, and it would be written over and lost. */
    if (snprintf(w->b, sizeof(w->b), "%s.part", w->a) < (int)sizeof(w->b) && lstat(w->b, &st) == 0) {
        w->rc = ZP_PACK_NOT_PACK;
        return 1;
    }
    int rc = zip_extract_one(w->fd, e, w->a);
    if (rc != ZIP_OK) {
        w->out->zrc = rc;
        w->rc = ZP_PACK_WRITE;
        return 1;
    }
    w->out->files++;
    w->out->bytes += e->uncomp > 0 ? e->uncomp : 0;
    w->done++;
    if (w->prog && w->total > 0) w->prog(w->done, w->total);
    return 0;
}

/* Step 2: what the old pack holds and the new one does not ship. w->a is <dest>/<rel>, w->b is
   <stage>/<rel>, both al / bl long. */
static inline int zp_pack_prune(zp_place_t *w, size_t al, size_t bl, int depth) {
    if (depth > ZP_PACK_DEPTH) return -1;
    size_t n = 0;
    char *names = zp_list_dir(w->a, &n);
    if (!names) return -1;
    int bad = 0;
    for (size_t i = 0; i < n; ) {
        const char *nm = names + i;
        size_t l = strlen(nm);
        i += l + 1;
        if (depth == 0 && !strcmp(nm, ZP_PACK_STAGE)) continue;
        if (al + 1 + l >= sizeof(w->a) || bl + 1 + l >= sizeof(w->b)) { bad = 1; continue; }
        w->a[al] = '/';
        memcpy(w->a + al + 1, nm, l + 1);
        w->b[bl] = '/';
        memcpy(w->b + bl + 1, nm, l + 1);
        struct stat so, sn;
        int has_old = lstat(w->a, &so) == 0;
        int has_new = lstat(w->b, &sn) == 0;
        if (has_old) {
            if (S_ISDIR(so.st_mode) && has_new && S_ISDIR(sn.st_mode)) {
                if (zp_pack_prune(w, al + 1 + l, bl + 1 + l, depth + 1)) bad = 1;
            } else if (S_ISDIR(so.st_mode)) {
                if (zp_rm_tree(w->a, sizeof(w->a), depth + 1, &w->out->removed)) bad = 1;
            } else if (!(has_new && S_ISREG(sn.st_mode))) {
                if (unlink(w->a) != 0) bad = 1;
                else w->out->removed++;
            }
            /* a file the new pack ships too is replaced in step 3, by rename */
        }
        w->a[al] = 0;
        w->b[bl] = 0;
    }
    free(names);
    return bad ? -1 : 0;
}

/* One try at putting the staged file (w->b) in its place (w->a). The staged name has to be GONE as well:
   a rename that answers 0 and replaces nothing would otherwise leave the old file, called the new one. */
static inline int zp_pack_moved(const zp_place_t *w) {
    struct stat st;
    return rename(w->b, w->a) == 0 && lstat(w->b, &st) != 0;
}

/* The staged file to its place, 1 once it is there: the replace first, and only then is the way cleared. */
static inline int zp_pack_put(const zp_place_t *w) {
    if (zp_pack_moved(w)) return 1;
    unlink(w->a);
    return zp_pack_moved(w);
}

/* Every folder on the way to w->a below the pack's own, made where it is missing; a folder entry's name
   ends in '/', so that folder is the last of them. 0 when one is not a folder after that: it could not be
   made, or an old file or link the prune could not remove stands there. A link is never walked through:
   the files behind it are somebody else's. */
static inline int zp_pack_way(zp_place_t *w) {
    struct stat st;
    for (char *s = strchr(w->a + strlen(w->phys) + 1, '/'); s; s = strchr(s + 1, '/')) {
        *s = 0;
        mkdir(w->a, 0777);
        int is_dir = lstat(w->a, &st) == 0 && S_ISDIR(st.st_mode);
        *s = '/';
        if (!is_dir) return 0;
    }
    return 1;
}

/* Step 3: every folder made, and every staged file to its place - all but manifest.json. */
static inline int zp_pack_commit_cb(const zip_ent_t *e, void *vp) {
    zp_place_t *w = (zp_place_t *)vp;
    char nm[600];
    int bad = 0;
    const char *rel = zp_pack_rel(w, nm, sizeof(nm), e, &bad);
    if (bad) { w->rc = ZP_PACK_COMMIT; return 0; }
    if (!rel) return 0;
    if (!strcmp(rel, "manifest.json")) { w->ver = 1; return 0; }
    if (snprintf(w->a, sizeof(w->a), "%s/%s", w->phys, rel) >= (int)sizeof(w->a) ||
        snprintf(w->b, sizeof(w->b), "%s/%s", w->stage, rel) >= (int)sizeof(w->b)) {
        w->rc = ZP_PACK_COMMIT;                  /* step 1 measured every name: never reached */
        return 0;
    }
    struct stat st;
    if (!zp_pack_way(w)) w->rc = ZP_PACK_COMMIT;
    else if (e->is_dir) return 0;
    else if (lstat(w->b, &st) != 0) return 0;    /* a name listed twice: its first entry moved it */
    else if (!zp_pack_put(w)) w->rc = ZP_PACK_COMMIT;
    return 0;                                /* the rest still goes in: more new is better */
}

/* Step 3's walk, and the same walk once more when a file did not move: its old copy may be gone already,
   and the staged one, which goes with the staging folder, is then the only one left. */
static inline int zp_pack_commit(zp_place_t *w, long long fsize) {
    for (int t = 0; t < 2; t++) {
        w->rc = 0;
        if (zip_walk(w->fd, fsize, zp_pack_commit_cb, w) != ZIP_OK) w->rc = ZP_PACK_COMMIT;
        if (!w->rc) break;
    }
    return w->rc;
}

/* Step 4: the version, tried twice as every file is. Its name and its place are known without the archive,
   so nothing of that is read here: a drive that fails now cannot make a whole pack "partly replaced". */
static inline int zp_pack_commit_version(zp_place_t *w) {
    if (!w->ver) return ZP_PACK_OK;                  /* the pack ships none */
    if (snprintf(w->a, sizeof(w->a), "%s/manifest.json", w->phys) >= (int)sizeof(w->a) ||
        snprintf(w->b, sizeof(w->b), "%s/manifest.json", w->stage) >= (int)sizeof(w->b))
        return ZP_PACK_COMMIT;                       /* step 0 measured every name: never reached */
    return zp_pack_put(w) || zp_pack_put(w) ? ZP_PACK_OK : ZP_PACK_COMMIT;
}

/* 1 when `dir` is an app folder. Uses w->b. */
static inline int zp_pack_is_app_dir(zp_place_t *w, const char *dir) {
    struct stat st;
    if (snprintf(w->b, sizeof(w->b), "%s/eboot.bin", dir) < (int)sizeof(w->b) && stat(w->b, &st) == 0)
        return 1;
    return snprintf(w->b, sizeof(w->b), "%s/sce_sys/param.json", dir) < (int)sizeof(w->b) &&
           stat(w->b, &st) == 0;
}

static inline int zp_pack_fail(zpack_t *out, int code) {
    out->err = code;
    out->ok = 0;
    snprintf(out->why, sizeof(out->why), "%s", zp_pack_why(code));
    return code;
}

static inline int zp_pack_place_one(const char *zip, const char *spec, const char *protect,
                                    zpack_t *out, void (*prog)(long long, long long)) {
    static zplan_t plan;                    /* about 13 KB - never on a payload's stack */
    static zp_place_t w;
    struct stat st;
    if (!zip || stat(zip, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0)
        return zp_pack_fail(out, ZP_PACK_READ);
    int fd = open(zip, O_RDONLY);
    if (fd < 0) return zp_pack_fail(out, ZP_PACK_READ);
    long long fsize = (long long)st.st_size;
    int prc = zip_plan_pack(fd, fsize, spec, protect, &plan, out);
    if (prc != ZIP_OK) { out->zrc = prc; close(fd); return zp_pack_fail(out, ZP_PACK_READ); }
    if (plan.unsafe[0]) { close(fd); return zp_pack_fail(out, ZP_PACK_UNSAFE); }
    if (!out->is_pack) { close(fd); return zp_pack_fail(out, ZP_PACK_NOT_PACK); }
    if (out->err) { close(fd); return zp_pack_fail(out, out->err); }

    memset(&w, 0, sizeof(w));
    w.fd = fd;
    w.top = out->top;
    w.tlen = strlen(out->top);
    w.out = out;
    w.prog = prog;
    w.total = out->files;
    int n = snprintf(w.phys, sizeof(w.phys), "%s%s", ZP_FS_ROOT, out->dest);
    int m = snprintf(w.stage, sizeof(w.stage), "%s/%s", w.phys, ZP_PACK_STAGE);
    if (n < 0 || m < 0 || m >= ZP_PACK_PATH_MAX) { close(fd); return zp_pack_fail(out, ZP_PACK_TOO_LONG); }

    /* Step 0: every name, before anything is written. */
    int zrc = zip_walk(fd, fsize, zp_pack_check_cb, &w);
    if (!w.rc && zrc != ZIP_OK) { out->zrc = zrc; w.rc = ZP_PACK_READ; }
    if (w.rc) { close(fd); return zp_pack_fail(out, w.rc); }

    /* The app's data root, /data/<x>: no app, no pack. */
    const char *xe = strchr(out->dest + 6, '/');      /* four components: there is one */
    size_t xl = xe ? (size_t)(xe - out->dest) : strlen(out->dest);
    snprintf(w.a, sizeof(w.a), "%s%.*s", ZP_FS_ROOT, (int)xl, out->dest);
    if (stat(w.a, &st) != 0 || !S_ISDIR(st.st_mode)) { close(fd); return zp_pack_fail(out, ZP_PACK_NO_APP); }
    /* From /data/<x> down to the destination: no app folder, and below /data/<x> nothing that is there
       and is not a folder - a link followed here would replace a folder somewhere else. */
    for (size_t i = xl; ; ) {
        snprintf(w.a, sizeof(w.a), "%s%.*s", ZP_FS_ROOT, (int)i, out->dest);
        if (zp_pack_is_app_dir(&w, w.a)) { close(fd); return zp_pack_fail(out, ZP_PACK_PROTECTED); }
        if (i > xl && lstat(w.a, &st) == 0 && !S_ISDIR(st.st_mode)) {
            close(fd);
            return zp_pack_fail(out, ZP_PACK_NOT_DIR);
        }
        if (!out->dest[i]) break;
        const char *nx = strchr(out->dest + i + 1, '/');
        i = nx ? (size_t)(nx - out->dest) : strlen(out->dest);
    }

    /* What is already there: a failure before the old pack is touched takes away only the empty
       folders this run made (a first install's pack folder and the launchers folder above it). */
    snprintf(w.b, sizeof(w.b), "%s", w.phys);
    while (lstat(w.b, &st) != 0) {
        char *sl = strrchr(w.b, '/');
        if (!sl || sl == w.b) break;
        *sl = 0;
    }
    size_t had = strlen(w.b);

    /* Step 1. A staging folder an interrupted run left behind is ours, and goes first. */
    snprintf(w.a, sizeof(w.a), "%s", w.stage);
    int code = 0;
    if (zp_rm_tree(w.a, sizeof(w.a), 0, &w.junk)) code = ZP_PACK_WRITE;
    if (!code) {
        mkparents(w.stage);
        if (mkdir(w.stage, 0777) != 0) code = ZP_PACK_WRITE;
    }
    if (!code) {
        out->files = 0;
        out->bytes = 0;
        zrc = zip_walk(fd, fsize, zp_pack_stage_cb, &w);
        if (!w.rc && zrc != ZIP_OK) { out->zrc = zrc; w.rc = ZP_PACK_WRITE; }
        if (!w.rc && out->files < 1) w.rc = ZP_PACK_WRITE;
        code = w.rc;
        if (code) {
            snprintf(w.a, sizeof(w.a), "%s", w.stage);
            zp_rm_tree(w.a, sizeof(w.a), 0, &w.junk);
        }
    }
    if (code) {
        snprintf(w.a, sizeof(w.a), "%s", w.phys);
        while (strlen(w.a) > had && rmdir(w.a) == 0) {      /* empty ones only */
            char *sl = strrchr(w.a, '/');
            if (!sl) break;
            *sl = 0;
        }
        close(fd);
        return zp_pack_fail(out, code);
    }

    /* Step 2: the old pack's files the new one does not ship. */
    snprintf(w.a, sizeof(w.a), "%s", w.phys);
    snprintf(w.b, sizeof(w.b), "%s", w.stage);
    int pruned_bad = zp_pack_prune(&w, strlen(w.a), strlen(w.b), 0) != 0;

    /* Step 3: the new files into place. Step 4: the version last, and only when all of that is done (the
       header comment). Then the staging folder goes - once the version has moved the pack is whole, and an
       empty folder of it that stayed is the next update's to clear. */
    code = zp_pack_commit(&w, fsize);
    close(fd);
    if (!code && !pruned_bad) code = zp_pack_commit_version(&w);
    snprintf(w.a, sizeof(w.a), "%s", w.stage);
    zp_rm_tree(w.a, sizeof(w.a), 0, &w.junk);
    if (code) return zp_pack_fail(out, code);
    if (pruned_bad) return zp_pack_fail(out, ZP_PACK_PRUNE);
    out->ok = 1;
    out->err = ZP_PACK_OK;
    return ZP_PACK_OK;
}

/* Put the pack in `zip` (a local archive) where `spec` maps its top folder. ZP_PACK_OK, or the
   ZP_PACK_* code with out->why the sentence. `prog` (may be NULL) is called with files written so
   far against the pack's file count, while the new tree is extracted. */
static inline int zp_pack_place(const char *zip, const char *spec, const char *protect,
                                zpack_t *out, void (*prog)(long long, long long)) {
    static volatile int running = 0;
    memset(out, 0, sizeof(*out));
    if (__sync_lock_test_and_set(&running, 1)) return zp_pack_fail(out, ZP_PACK_BUSY);
    int rc = zp_pack_place_one(zip, spec, protect, out, prog);
    __sync_lock_release(&running);
    return rc;
}

/* The pack's own version: `version` in <dest>/manifest.json (SwitchLauncher writes the tag's
   numbers there). 1 and `out` filled, or 0. */
static inline int zp_pack_version(const char *dest, char *out, size_t outsz) {
    if (outsz) out[0] = 0;
    if (!dest || dest[0] != '/' || strstr(dest, "..") || outsz < 2) return 0;
    char path[1100];
    int n = snprintf(path, sizeof(path), "%s%s/manifest.json", ZP_FS_ROOT, dest);
    if (n < 0 || n >= (int)sizeof(path)) return 0;
    int f = open(path, O_RDONLY);
    if (f < 0) return 0;
    size_t cap = 64 * 1024;
    char *buf = (char *)malloc(cap + 1);
    if (!buf) { close(f); return 0; }
    size_t got = 0;
    while (got < cap) {
        ssize_t r = read(f, buf + got, cap - got);
        if (r < 0 && errno == EINTR) continue;
        if (r <= 0) break;
        got += (size_t)r;
    }
    close(f);
    buf[got] = 0;
    int ok = json_str_after(buf, "version", out, outsz) != NULL && out[0];
    free(buf);
    if (!ok && outsz) out[0] = 0;
    return ok;
}

#endif /* PMS_ZPLAN_H */
