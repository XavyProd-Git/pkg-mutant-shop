/* pms_keep.h - WHAT THE BOOT KEEPS, AND WHEN A PAYLOAD MAY BE RESTARTED, DECIDED ONE WAY.
 *
 * Two questions both consoles answer and used to answer differently:
 *
 *   1. At boot, which bytes does our payload folder (PB_DIR) keep for a payload this build
 *      carries - the file already there, the bundled copy, or the copy Payload Manager / GoldHEN
 *      starts it from? 3.99.4 answered by note TAG and file SIZE, so a phone place with no tag, a
 *      3.99.4 companion's send (no note at all) and every update whose tag this build could not
 *      compare were overwritten by the bundle at the next power cycle - "updates come back".
 *      Now the answer is by sha256, and a file somebody delivered on purpose is never replaced by
 *      a guess (CONTRACT_3995 B4).
 *   2. May a running payload be restarted - after an Update (pms_restart_decide, C3.1) or on the
 *      owner's own Restart press (pms_explicit_restart_decide, C3.2)? The companion
 *      (payloads.restart_decision / explicit_restart_decision) and the page (phbRestartWanted /
 *      phbExplicitRestart) carry the same two tables; tools/test_boot_keep_c.py runs this copy
 *      over the shared case files so the three cannot drift.
 *   3. May an address a device announced be kept as a PC (pms_pc_addr_ok, E6/E7)? Every address
 *      in a console's PC table is dialled, so the two consoles keep the same ones.
 *
 * Pure functions: no file I/O, no hashing, no locks, no allocation. The caller reads every sha
 * (fp_sha_now), parses the note (pms_note.h) and does every write the answer asks for. The version
 * rule is passed in (ver_cmp: 1 newer, -1 older, 0 the same, -2 cannot tell), because the PS4
 * defines it further down its file than it includes this.
 *
 * Every string an answer points to is either one of the caller's inputs or a literal here, so an
 * answer is valid for as long as the inputs are.
 */
#ifndef PMS_KEEP_H
#define PMS_KEEP_H

#include "pms_note.h"

/* ---- the literal lists ------------------------------------------------------------------- */

/* THE NEVER SET: never staged at boot and never restarted by any lane, automatic or explicit.
   A HEN, kstuff or a loader must not run twice in one boot, killing Payload Manager kills the
   manager itself, and the installer must match the shop that spawns it. 4.0.0 (CONTRACT E7.13):
   NoUpdate changes the console's DNS, PSWloader and the Bazzite loader start another system, the
   two debuggers open the console's memory to the network, PS Patch System patches the system shell,
   and BrowserPS5's file is an installer - each runs only when somebody presses for it.
   A name here is the file's stem in lower case, without its version. The same literal list is
   payloads.NEVER_AUTO and the page's PHB_NEVER_AUTO; tools/test_payloads.py checks the three. */
static const char *const PMS_NEVER_AUTO[] = {
    "pldmgr", "pms-installer", "pkg-mutant-shop", "kstuff", "onionhen", "hyperhen",
    "webkit-autoloader-installer", "ps5-linux-loader", "byepervisor", "byepervisor-reborn",
    "byepervisor_reborn", "etahen",
    "noupdate", "pswloader", "browserps5", "bazzite-bootc-loader", "ps4debug-ng", "ps5debug-ng",
    "patch-bundle-loader-prospero",
    "eymenhuda-elninoautoloader",   /* 4.0.3: the El Nino autoloader installer, offered now - an installer */
    "nexhen"                        /* 4.0.4: nexHEN, a homebrew enabler offered now */
};
#define PMS_NEVER_AUTO_COUNT ((int)(sizeof(PMS_NEVER_AUTO) / sizeof(PMS_NEVER_AUTO[0])))

/* LOADED ONCE IN ONE BOOT, WHATEVER IS PRESSED (4.0.0): kstuff and the homebrew enablers. Each patches the
   kernel for as long as the console is on, so a second one finds the first one's patches, and ending the
   first is reported to panic the console. A new copy starts when the console starts again.
   payloads.ONCE_PER_BOOT is the same list; tools/test_payloads.py checks the two. (4.0.4: and
   nexHEN.) */
static const char *const PMS_ONCE_PER_BOOT[] = {
    "kstuff", "onionhen", "hyperhen", "byepervisor", "byepervisor-reborn", "byepervisor_reborn", "etahen", "nexhen"
};
#define PMS_ONCE_PER_BOOT_COUNT ((int)(sizeof(PMS_ONCE_PER_BOOT) / sizeof(PMS_ONCE_PER_BOOT[0])))

/* ONE THAT TAKES ITS OWN RUNNING COPY'S PLACE WHEN IT IS STARTED AGAIN (4.0.0): OmniPad and Kraken Mount ask the one that
   runs to end, PS Patch System replaces its own parts. No restart finds their process, and none is needed - so
   /api/payloads/load starts these once more where a press says so (again=1), and nothing else beside itself.
   payloads.SELF_REPLACING is the same list; tools/test_payloads.py checks the two. (4.0.4: and
   PS5Upload's helper, whose new copy asks the running one to end and waits for it - a kill there skips the clean-up
   its own exit does.) */
static const char *const PMS_SELF_REPLACING[] = { "omnipad", "kraken-mount", "patch-bundle-loader-prospero", "ps5upload" };
#define PMS_SELF_REPLACING_COUNT ((int)(sizeof(PMS_SELF_REPLACING) / sizeof(PMS_SELF_REPLACING[0])))

/* THE GAME-GUARD SET: restarting one of these can pull a running game out from under the owner.
   ShadowMountPlus, ps4mount and Kraken Mount (4.0.0) mount games; nanodns is the console's DNS when
   it points at 127.0.0.1. payloads.GAME_GUARD and the page's PHB_GAME_GUARD are the same list. */
static const char *const PMS_GAME_GUARD[] = { "shadowmountplus", "ps4mount", "nanodns", "kraken-mount" };
#define PMS_GAME_GUARD_COUNT ((int)(sizeof(PMS_GAME_GUARD) / sizeof(PMS_GAME_GUARD[0])))

/* ASCII case-insensitive equality; NULL equals only NULL. Not strcasecmp: neither header may
   depend on what each SDK's libc names it. */
static inline int pms_eq_ci(const char *a, const char *b) {
    if (!a || !b) return a == b;
    for (; *a && *b; a++, b++) {
        char x = *a, y = *b;
        if (x >= 'A' && x <= 'Z') x = (char)(x - 'A' + 'a');
        if (y >= 'A' && y <= 'Z') y = (char)(y - 'A' + 'a');
        if (x != y) return 0;
    }
    return *a == *b;
}

/* ASCII white space: what Python's str.strip() and JavaScript's trim() both take off a word. */
static inline int pms_ws(char c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\v' || c == '\f' || c == '\r';
}

/* A WORD FROM A CATALOGUE OR A REQUEST IS READ TRIMMED AND IN ANY CASE. payloads._decision_inputs
   and the page's phbRestartRule lowercase and trim every stem and on_update before they compare,
   so " ftpsrv " is ftpsrv and "MANUAL" is manual there; compared exactly here, the shared case
   file split the three (an explicit restart allowed for a manual payload). `lit` is one of this
   file's lowercase literals. */
static inline int pms_word_is(const char *s, const char *lit) {
    if (!s || !lit) return 0;
    while (pms_ws(*s)) s++;
    size_t n = strlen(s), m = strlen(lit);
    while (n && pms_ws(s[n - 1])) n--;
    if (n != m) return 0;
    for (size_t i = 0; i < n; i++) {
        char x = s[i];
        if (x >= 'A' && x <= 'Z') x = (char)(x - 'A' + 'a');
        if (x != lit[i]) return 0;
    }
    return 1;
}

static inline int pms_in_list(const char *const *list, int n, const char *stem) {
    if (!stem || !stem[0]) return 0;
    for (int i = 0; i < n; i++)
        if (pms_word_is(stem, list[i])) return 1;
    return 0;
}

static inline int pms_never_auto(const char *stem) {
    return pms_in_list(PMS_NEVER_AUTO, PMS_NEVER_AUTO_COUNT, stem);
}

static inline int pms_once_per_boot(const char *stem) {
    return pms_in_list(PMS_ONCE_PER_BOOT, PMS_ONCE_PER_BOOT_COUNT, stem);
}

static inline int pms_self_replacing(const char *stem) {
    return pms_in_list(PMS_SELF_REPLACING, PMS_SELF_REPLACING_COUNT, stem);
}

static inline int pms_game_guard(const char *stem) {
    return pms_in_list(PMS_GAME_GUARD, PMS_GAME_GUARD_COUNT, stem);
}

/* ---- restart decisions (CONTRACT_3995 C3) ------------------------------------------------ */

/* TWO NAMES, BOTH CHECKED. `stem` is the catalogue's (the file's stem, the PAYLOAD_POLICY key);
   `proc` is the name Payload Manager lists the process under, when the catalogue gives one (F2).
   The NEVER set, the game-guard set and the ftpsrv transfer rule are keyed by catalogue stems, so
   a caller that handed over only the process name would let Payload Manager be restarted under a
   name of its own. Every set test here looks at both names, so either order is safe; only the
   restart worker's pid match uses `proc` alone. */
typedef struct {
    const char *stem;        /* the catalogue stem */
    const char *proc;        /* the process name when it differs; NULL or "" = the same as stem */
    const char *plat;        /* "PS5" or "PS4" */
    int running;             /* > 0 only when it is known to run; 0 and -1 (unknown) are not */
    int ours;                /* this shop's own ELF */
    const char *on_update;   /* "restart", "stage", "manual", "run-once" or "self-update" (4.0.0, D6);
                                NULL or "" = the C3.4 default */
    int jailbreak;           /* catalogue layer == "jailbreak" */
    int helper;              /* a helper extra (helper_for) */
    int game_guard;          /* catalogue game_guard; the stem's membership of the set counts too */
    int game_running;        /* a non-system big app is running (A1 `game`) */
    int transfer_running;    /* pms_transfer_running(): the console busy, or the PC pushing to it */
} pms_restart_in;

typedef struct {
    const char *action;      /* update: "stage" | "restart"; explicit: "refuse" | "restart" | "restart-ours" */
    const char *why;         /* "" when it restarts */
} pms_restart_out;

/* A2/C3: a transfer is running when the console says it is busy (leaving out the job that is
   asking, which the caller knows) or the PC has one queued for this console. */
static inline int pms_transfer_running(int busy, int pc_busy) {
    return busy != 0 || pc_busy != 0;
}

/* C3.4: what on_update means when the catalogue leaves it out. A jailbreak-layer item, ours and a
   helper are only ever staged; any other payload is restarted. A word this rule does not know is
   read as "stage": an unknown policy never restarts anything.
   4.0.0 (CONTRACT D6): two more words, both stage-only for a RESTART - "run-once" (an installer whose
   update is ONE run of the staged copy, done by its own action, POST /api/payloads/run-once) and
   "self-update" (Payload Manager, which switches to the copy placed in its own folder at its next
   start, or by its own hand-over). The jailbreak rule stays first: the catalogue's generator makes a
   jailbreak entry's word "stage" whatever it says. */
static inline const char *pms_on_update_eff(const pms_restart_in *in) {
    const char *u = in->on_update;
    while (u && pms_ws(*u)) u++;
    if (u && u[0]) {
        if (pms_word_is(u, "restart"))     return "restart";
        if (pms_word_is(u, "stage"))       return "stage";
        if (pms_word_is(u, "manual"))      return "manual";
        if (pms_word_is(u, "run-once"))    return "run-once";
        if (pms_word_is(u, "self-update")) return "self-update";
        return "stage";
    }
    return (in->jailbreak || in->ours || in->helper) ? "stage" : "restart";
}

static inline int pms_restart_never(const pms_restart_in *in) {
    return pms_never_auto(in->stem) || pms_never_auto(in->proc);
}

static inline int pms_restart_guarded(const pms_restart_in *in) {
    return (in->game_guard || pms_game_guard(in->stem) || pms_game_guard(in->proc))
           && in->game_running;
}

static inline int pms_restart_transfer(const pms_restart_in *in) {
    return (pms_word_is(in->stem, "ftpsrv") || pms_word_is(in->proc, "ftpsrv"))
           && in->transfer_running;
}

static inline void pms_restart_set(pms_restart_out *out, const char *action, const char *why) {
    out->action = action;
    out->why = why;
}

/* C3.1: WHAT AN UPDATE DOES TO A PAYLOAD THAT MAY BE RUNNING. "stage" puts the new bytes where it
   starts from and leaves the running copy alone; "restart" stops it and starts the new one. */
static inline void pms_restart_decide(const pms_restart_in *in, pms_restart_out *out) {
    if (in->running <= 0)                    { pms_restart_set(out, "stage", "not-running"); return; }
    if (in->ours || pms_restart_never(in))   { pms_restart_set(out, "stage", "never"); return; }
    if (in->jailbreak)                       { pms_restart_set(out, "stage", "jailbreak-layer"); return; }
    if (in->helper)                          { pms_restart_set(out, "stage", "helper"); return; }
    if (pms_eq_ci(in->plat, "PS4"))          { pms_restart_set(out, "stage", "ps4-cannot-stop"); return; }
    const char *u = pms_on_update_eff(in);
    if (!strcmp(u, "manual"))                { pms_restart_set(out, "stage", "manual"); return; }
    if (!strcmp(u, "run-once"))              { pms_restart_set(out, "stage", "run-once"); return; }
    if (!strcmp(u, "self-update"))           { pms_restart_set(out, "stage", "self-update"); return; }
    if (strcmp(u, "restart") != 0)           { pms_restart_set(out, "stage", "stage-only"); return; }
    if (pms_restart_guarded(in))             { pms_restart_set(out, "stage", "game-running"); return; }
    if (pms_restart_transfer(in))            { pms_restart_set(out, "stage", "transfer-running"); return; }
    pms_restart_set(out, "restart", "");
}

/* C3.2: THE OWNER'S OWN RESTART PRESS. Always armed and pressed twice, so the stage-only rule does
   not apply; everything that protects the console or a game still does. Ours restarts through the
   existing hand-over ("restart-ours"), which only the PC performs. */
static inline void pms_explicit_restart_decide(const pms_restart_in *in, pms_restart_out *out) {
    if (in->ours)                            { pms_restart_set(out, "restart-ours", ""); return; }
    if (in->running <= 0)                    { pms_restart_set(out, "refuse", "not-running"); return; }
    if (pms_restart_never(in))               { pms_restart_set(out, "refuse", "never"); return; }
    if (in->jailbreak)                       { pms_restart_set(out, "refuse", "jailbreak-layer"); return; }
    if (in->helper)                          { pms_restart_set(out, "refuse", "helper"); return; }
    if (pms_eq_ci(in->plat, "PS4"))          { pms_restart_set(out, "refuse", "ps4-cannot-stop"); return; }
    if (!strcmp(pms_on_update_eff(in), "manual")) { pms_restart_set(out, "refuse", "manual"); return; }
    /* 4.0.0 (D6): an installer is run once by its own action, and Payload Manager switches by its own
       placement - neither is restarted, not even by a press */
    if (!strcmp(pms_on_update_eff(in), "run-once"))    { pms_restart_set(out, "refuse", "run-once"); return; }
    if (!strcmp(pms_on_update_eff(in), "self-update")) { pms_restart_set(out, "refuse", "self-update"); return; }
    if (pms_restart_guarded(in))             { pms_restart_set(out, "refuse", "game-running"); return; }
    if (pms_restart_transfer(in))            { pms_restart_set(out, "refuse", "transfer-running"); return; }
    pms_restart_set(out, "restart", "");
}

/* A7.2: why a payload is still running the old copy, from the explicit decision on the same
   facts. "" when nothing is pending (it is not running, or the reason is not one of the table's). */
static inline const char *pms_pending_why(const pms_restart_out *x, int autoload) {
    if (!x || !x->action) return "";
    if (!strcmp(x->action, "restart") || !strcmp(x->action, "restart-ours")) return "restart";
    const char *w = x->why ? x->why : "";
    if (!strcmp(w, "game-running"))      return "game-running";
    if (!strcmp(w, "transfer-running"))  return "transfer-running";
    if (!strcmp(w, "ps4-cannot-stop") || !strcmp(w, "manual")) return "restart-console";
    if (!strcmp(w, "never") || !strcmp(w, "jailbreak-layer") || !strcmp(w, "helper"))
        return autoload ? "next-boot" : "restart-console";
    /* 4.0.0 (D6): Payload Manager starts the copy in its own folder at its next start, autoloaded or
       not; an installer leaves nothing running, so nothing of it is pending */
    if (!strcmp(w, "self-update")) return "next-boot";
    return "";
}

/* D1: the queue row's `next` for a pending reason. */
static inline const char *pms_next_for_why(const char *why) {
    if (!why || !why[0]) return "";
    if (!strcmp(why, "game-running"))     return "after-game";
    if (!strcmp(why, "transfer-running")) return "after-transfer";
    return why;
}

/* WHY A RESTART WAS LEFT OUT, SAID AS A SENTENCE (D1, D2). A restart step that did not run carries
   its reason for people to read: the console's own Queue and every PC's mirror of it print the
   step's msg, and "game-running" is a code, not something to show the owner. These are the PC's own
   words for the same codes (_PL_SKIP_SAID in companion/server.py; tools/test_boot_keep_c.py holds
   the two equal), so a step reads the same whichever lane did the work. The code itself stays in
   the job's `why`. A code nobody wrote words for still reads as a sentence, never as itself. */
static inline const char *pms_restart_said(const char *why) {
    static const char *const SAID[][2] = {
        { "game-running",     "A game is running" },
        { "transfer-running", "A transfer is running" },
        { "never",            "This app never restarts it" },
        { "jailbreak-layer",  "This app never restarts it" },
        { "helper",           "A helper is started from Payload Manager" },
        { "ps4-cannot-stop",  "A PS4 cannot stop a payload" },
        { "manual",           "It is stopped and started from its own panel" },
        { "run-once",         "An installer is run once, never restarted" },
        { "self-update",      "It switches to the new copy itself at its next start" },
        { "stage-only",       "The new copy waits for its next start" },
        { "busy",             "Another restart was running" },
        { "not-in-catalogue", "The console does not know it" },
        { "not-running",      "It is not running" },
    };
    for (size_t i = 0; why && i < sizeof(SAID) / sizeof(SAID[0]); i++)
        if (!strcmp(why, SAID[i][0])) return SAID[i][1];
    return "It was not restarted";
}

/* THE TRANSPORT'S WORDS, FIT FOR A SCREEN (D2). A console download that did not finish says why in
   brackets - "The download did not finish (connection dropped at 1234 bytes)." - and that sentence is
   its step, its job's msg and A1's `err`, which every PC's mirror of it shows. The transports write
   for the log: a raw code ("connect=0x80431234", "... (0x8095f006)") or the path they could not
   write ("cannot write /mnt/usb0/..."), which tell the person reading the row nothing they can act
   on. This keeps their words and drops the rest: a bracketed code goes, a reply made only of codes
   becomes one plain sentence, and so does a file that could not be created. The caller logs the raw
   words first, so nothing is lost for whoever has to find out why. `out` is one line of at most
   osz - 1 bytes, never cut inside a character; "" when there were no words. */
#define PMS_PLAIN_NO_LINK "this console's connection to that site failed"
#define PMS_PLAIN_NO_FILE "the file could not be created on that drive"
static inline int pms_plain_hexd(char c) {
    return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f') || (c >= 'A' && c <= 'F');
}
/* "0x" and at least one hex digit, at s. */
static inline int pms_plain_code_at(const char *s) {
    return s[0] == '0' && (s[1] == 'x' || s[1] == 'X') && pms_plain_hexd(s[2]);
}
static inline void pms_plain_words(const char *raw, char *out, size_t osz) {
    char t[512];
    size_t n = 0, i = 0;
    int codes = 0, open_code = 0, letters = 0;
    if (!out || !osz) return;
    out[0] = 0;
    if (!raw || !raw[0]) return;
    /* the path is where it failed, not what to do about it */
    if (!strncmp(raw, "cannot write ", 13)) { snprintf(out, osz, "%s", PMS_PLAIN_NO_FILE); return; }
    while (raw[i]) {
        size_t j = i + (raw[i] == ' ');
        if (raw[j] == '(' && pms_plain_code_at(raw + j + 1)) {        /* " (0x8095f006)" */
            size_t k = j + 3;
            while (pms_plain_hexd(raw[k])) k++;
            if (raw[k] == ')') { i = k + 1; codes++; continue; }
        }
        if (i == 0 || raw[i - 1] == ' ') {                              /* "connect=0x80431234" */
            size_t k = i;
            while (raw[k] && raw[k] != ' ' && raw[k] != '=') k++;
            if (k > i && raw[k] == '=' && pms_plain_code_at(raw + k + 1)) {
                size_t m = k + 3;
                while (pms_plain_hexd(raw[m])) m++;
                if (!raw[m] || raw[m] == ' ') {
                    if (k - i == 4 && !strncmp(raw + i, "open", 4)) open_code = 1;
                    codes++;
                    i = m;
                    continue;
                }
            }
        }
        if (n + 1 >= sizeof(t)) {
            /* full: never keep half of a character */
            if ((((unsigned char)raw[i]) & 0xC0) == 0x80) {
                while (n > 0 && (((unsigned char)t[n - 1]) & 0xC0) == 0x80) n--;
                if (n > 0 && ((unsigned char)t[n - 1]) >= 0xC0) n--;
            }
            break;
        }
        t[n++] = raw[i++];
    }
    t[n] = 0;
    pms_note_clean(t, n, out, osz - 1);
    for (size_t k = 0; out[k]; k++) {
        if ((out[k] >= 'a' && out[k] <= 'z') || (out[k] >= 'A' && out[k] <= 'Z')) letters = 1;
        /* a code in a shape this does not know: the whole answer is the plain sentence */
        if (pms_plain_code_at(out + k)) { codes++; letters = 0; break; }
    }
    if (codes && !letters) snprintf(out, osz, "%s", open_code ? PMS_PLAIN_NO_FILE : PMS_PLAIN_NO_LINK);
}

/* ---- what may be kept as a PC (CONTRACT E6, E7) ----------------------------------------- */

/* A PORT OF EITHER CONSOLE'S OWN STACK. A PC's companion answers on a port of its own (8710, or
   a spare one for a test run); nothing a PC runs listens on these, and a plain HTTP request sent
   to one of them is not harmless: an ELF loader reads it as a payload, and one bare connection to
   GoldHEN's loader stops it listening until the next boot. Refused on ANY address, because the
   other console on the network is an address too. Every port the catalogue names for a payload of
   either console is here, but our own 8710, which is also a companion's (test_boot_keep_c holds
   the catalogue and this list together). */
static inline int pms_pc_port_refused(int port) {
    static const int OWN[] = {
        9020, 9021,     /* the ELF loaders */
        9090,           /* GoldHEN's loader (a PS4) */
        2121, 1337,     /* GoldHEN's FTP and its other listener; the FTP servers on a PS5 */
        8084,           /* Payload Manager */
        9045,           /* OmniPad's controller-frame injector, which nothing may touch */
        8095,           /* OmniPad's own API */
        8105,           /* OmniPad CE's dashboard (4.0.4) */
        10101,          /* ShadowMountPlus's own API */
        8097,           /* Kraken Mount's page and API */
        8770,           /* ps4mount's API, on either console */
        744, 755, 1010, /* ps5debug-NG and ps4debug-NG: command, events, discovery (3232 is their log) */
        53,             /* nanodns, a console's own DNS */
        3232, 9081,     /* the kernel log listeners */
        9028,           /* a HEN's own control port */
        12800,          /* the old install daemon's */
    };
    for (size_t i = 0; i < sizeof(OWN) / sizeof(OWN[0]); i++)
        if (OWN[i] == port) return 1;
    return 0;
}

/* WHAT AN ANNOUNCEMENT MAY LEAVE IN A CONSOLE'S PC TABLE (3.99.5). /api/register-pc is a GET that
   any device on the network can send - a browser sends no Sec-Fetch headers to a private http
   address - and every address the table holds is dialled: by the release question the console
   asks a PC (E7), by the library merge, and by every window that adopts a PC from /api/companion.
   So only ANOTHER MACHINE is kept: four dotted numbers (one to three digits, no leading zero, each
   at most 255), never 0.x, 127.x or 255.255.255.255, never the console's own address (`self`; NULL
   when it is not known), and never a port of either console's own stack. Four dotted numbers also
   keep a quote out of every reply that prints the address. The PS4's pc_addr_ok was the first copy
   of this rule; this one holds the ports of both consoles. 1 when it may be kept. */
static inline int pms_pc_addr_ok(const char *ip, int port, const char *self) {
    if (!ip || port <= 0 || port > 65535 || pms_pc_port_refused(port)) return 0;
    unsigned o[4] = { 0, 0, 0, 0 };
    const char *p = ip;
    for (int i = 0; i < 4; i++) {
        int digits = 0;
        while (p[digits] >= '0' && p[digits] <= '9') digits++;
        if (digits < 1 || digits > 3 || (digits > 1 && p[0] == '0')) return 0;
        for (int k = 0; k < digits; k++) o[i] = o[i] * 10 + (unsigned)(p[k] - '0');
        if (o[i] > 255) return 0;
        p += digits;
        if (i < 3 && *p++ != '.') return 0;
    }
    if (*p || o[0] == 0 || o[0] == 127 || (o[0] & o[1] & o[2] & o[3]) == 255) return 0;
    return !self || strcmp(ip, self) != 0;
}

/* ---- the console's own guard: its PAYLOAD_POLICY row ------------------------------------- */

/* One row of the generated PAYLOAD_POLICY[] (payload_versions.h), as the console reads it. The
   console parses no catalogue, so this row is the only place it learns that a stem is a HEN, a
   helper or a manual one. */
typedef struct {
    int  jailbreak, helper, game_guard;
    char on_update;          /* 'r', 's', 'm', 'o' (run-once) or 'u' (self-update); anything else never
                                restarts */
    const char *stem;        /* the row's catalogue stem (PMS_POLICY_ROW fills it); NULL = unknown */
} pms_policy;

/* The generated row's char as a word. 4.0.0 (CONTRACT D6): 'o' run-once and 'u' self-update; a char
   this build does not know is "stage", so a table newer than the console restarts nothing it cannot
   name. */
static inline const char *pms_policy_word(char c) {
    return c == 'r' ? "restart" : c == 'm' ? "manual" : c == 'o' ? "run-once" : c == 'u' ? "self-update"
                                                                                   : "stage";
}

/* WHICH PAYLOAD_POLICY ROW IS THIS PAYLOAD'S. By the catalogue stem first, then by the process
   name: the generated table keys xpsemu-helper by its stem with proc "helper", and "helper" is
   all Payload Manager's list shows of it. One row's stem and proc against the payload's: 2 is a
   match by stem, 1 a match by process name (the row's proc, or its stem when it has none; the
   payload's proc, or its stem when it has none), 0 none. */
static inline int pms_policy_match(const char *row_stem, const char *row_proc, const char *stem,
                                   const char *proc) {
    const char *rp = (row_proc && row_proc[0]) ? row_proc : row_stem;
    const char *pn = (proc && proc[0]) ? proc : stem;
    if (stem && stem[0] && pms_eq_ci(row_stem, stem)) return 2;
    if (pn && pn[0] && rp && pms_eq_ci(rp, pn)) return 1;
    return 0;
}

/* The best row over a whole table: a stem match beats a process-name match, and the first row
   wins a tie. -1 when none matches. Walks the rows by their size because the generated row type
   has no name; PMS_POLICY_FIND is how a caller uses it. */
static inline int pms_policy_pick(int count, const char *stem, const char *proc,
                                  const void *stem0, const void *proc0, size_t stride) {
    int best = -1, rank = 0;
    for (int i = 0; i < count; i++) {
        const char *rs, *rp;
        memcpy(&rs, (const unsigned char *)stem0 + (size_t)i * stride, sizeof(rs));
        memcpy(&rp, (const unsigned char *)proc0 + (size_t)i * stride, sizeof(rp));
        int m = pms_policy_match(rs, rp, stem, proc);
        if (m > rank) { rank = m; best = i; }
    }
    return best;
}

/* k = PMS_POLICY_FIND(PAYLOAD_POLICY, PAYLOAD_POLICY_COUNT, stem, proc); then, when k >= 0,
   PMS_POLICY_ROW(PAYLOAD_POLICY, k, &row) and pass &row to pms_console_restart_decide (NULL when
   k < 0: no row, never restarted). */
#define PMS_POLICY_FIND(tab, count, want_stem, want_proc)                                      \
    pms_policy_pick((count), (want_stem), (want_proc), &(tab)[0].stem, &(tab)[0].proc,        \
                    sizeof((tab)[0]))
#define PMS_POLICY_ROW(tab, k, row)                                                            \
    ((row)->jailbreak = (tab)[k].jailbreak != 0, (row)->helper = (tab)[k].helper != 0,          \
     (row)->game_guard = (tab)[k].game_guard != 0, (row)->on_update = (tab)[k].on_update,      \
     (row)->stem = (tab)[k].stem)

/* DEFENCE IN DEPTH (C3.3). A restart=1 that reaches the console is decided again here from the
   console's own facts and its own policy row - whatever the request said about the stem. `facts`
   carries stem, proc, plat, running, ours, game_running and transfer_running; its jailbreak, helper,
   game_guard and on_update are IGNORED and taken from `row` instead. A stem with no row is never
   restarted ("not-in-catalogue"), and the console never restarts itself: ours is the PC's
   hand-over ("ours"). `explicit_press` selects C3.2 instead of C3.1.
   A ROW FOUND BY A PROCESS NAME DECIDES BY ITS CATALOGUE STEM. The NEVER and game-guard sets are
   catalogue stems, so when the row's stem is not the name the facts carry, the decision runs on
   the row's stem with that name as the process name. */
static inline void pms_console_restart_decide(const pms_restart_in *facts, const pms_policy *row,
                                              int explicit_press, pms_restart_out *out) {
    pms_restart_in in = *facts;
    if (row && row->stem && row->stem[0] && !pms_eq_ci(row->stem, facts->stem)) {
        in.proc = (facts->proc && facts->proc[0]) ? facts->proc : facts->stem;
        in.stem = row->stem;
    }
    in.jailbreak  = row ? row->jailbreak : 0;
    in.helper     = row ? row->helper : 0;
    in.game_guard = row ? row->game_guard : 0;
    in.on_update  = row ? pms_policy_word(row->on_update) : "";
    if (explicit_press) pms_explicit_restart_decide(&in, out);
    else                pms_restart_decide(&in, out);
    const char *no = explicit_press ? "refuse" : "stage";
    if (!strcmp(out->action, "restart-ours"))        pms_restart_set(out, no, "ours");
    else if (!strcmp(out->action, "restart") && !row) pms_restart_set(out, no, "not-in-catalogue");
}

/* ---- the boot keep rule (CONTRACT_3995 B4) ----------------------------------------------- */

enum { PMS_KEEP_FILE = 1, PMS_WRITE_BUNDLE = 2, PMS_ADOPT_SLOT = 3 };

/* "" IS "THERE IS NONE", NEVER "COULD NOT TELL". A PB_DIR file that exists but could not be hashed
   must not be passed as file_sha "" - that reads as no file, and the bundle would be written over
   bytes somebody delivered. The caller leaves such a row as it is and logs it. A slot that could
   not be hashed may be passed as "": the rule then never adopts, pairs with or stages it. */
typedef struct {
    const char     *file_sha;      /* PB_DIR's file, "" when there is no file */
    const char     *bundle_sha;    /* the copy this build carries */
    const char     *bver;          /* the bundle's release, "" when the catalogue gives none */
    const pms_note *note;          /* PB_DIR's note for the stem, parsed; NULL when there is none */
    const char     *known_v;       /* file_sha named by the journal or PAYLOAD_KNOWN (A3 1 and 3) */
    const char     *slot_sha;      /* PS5 primary slot / PS4 primary GoldHEN copy, "" = none */
    const char     *slot_v;        /* that copy's version by A3, "" = unknown */
    int             slot_writable; /* 0 for a NEVER stem, our own ELF, pms-installer */
    int             may_stage;     /* PS5 !autostart_disabled(); PS4 1 */
    int             own_build;     /* pms-installer: built with this shop, carries no bver */
    /* WHOSE BYTES EACH COPY IS (4.0.0, CONTRACT D2), for a FAMILY stem - one that two catalogue
       projects ship (kstuff-lite and Kstuff-NG are both kstuff). Each is the owner/repo of that copy:
       its sha's PAYLOAD_KNOWN `from`, else the one project marker its bytes carry; "" when it cannot
       be proven. ALL THREE "" (or NULL) FOR EVERY OTHER STEM, and the rule is then 3.99.5's to the
       byte. For a family stem the bundle is always proven: the generator refuses a build whose
       embedded copy carries no marker, or one that disagrees with its sha. */
    const char     *file_from;     /* PB_DIR's file */
    const char     *bundle_from;   /* the copy this build carries */
    const char     *slot_from;     /* the slot's copy (PS5 primary slot / PS4 primary GoldHEN copy) */
    /* A PAYLOAD THAT IS PUBLISHED NOWHERE (4.0.0; the PS5's packed rows): 1, and a file nobody can name is the
       user's own - a build this shop does not know yet, as a rule a newer one - that no download can give
       back once the bundle is written over it. 0 for every other row, and the rule is then as it was. */
    int             only_copy;
    /* WHAT THIS BUILD'S OWN TABLES CALL file_sha (4.0.4): PAYLOAD_KNOWN's version for those bytes, else bver when they
       are the bundle's own - never the journal, never a note. "" (or NULL) when the tables do not name them, and the
       rule is then as it was. A note that names the file but calls it NEWER than this is no name (step 1); a note over
       bytes other than the bundle's that calls them OLDER is read as this name, whoever wrote it (4.0.4).
       Last, so a caller that does not fill it in is unchanged. */
    const char     *table_v;
} pms_keep_in;

typedef struct {
    int         action;            /* PMS_KEEP_FILE / PMS_WRITE_BUNDLE / PMS_ADOPT_SLOT */
    const char *why;               /* one word for the boot log */
    const char *fv;                /* the file's version (step 1), "" when unknown */
    int         delivered;         /* a press (or an adoption) put these bytes here */
    int         paired;            /* PB_DIR holds what the slot holds */
    int         write_bytes;       /* PB_DIR's bytes change: write the bundle, or copy the slot */
    int         write_note;        /* write note_tag / note_sha / note_by as PB_DIR's note */
    const char *note_tag, *note_sha, *note_by;
    const char *pv, *ps, *pby;     /* PB_DIR once final: version, sha, the note's by */
    int         stage_slot;        /* step 3: put PB_DIR's file into the slot (pb_stage_keep_ran) */
    const char *pfrom;             /* D2: PB_DIR once final, its project ("" for a stem that is not
                                      a family, or bytes nobody can prove) */
} pms_keep_out;

static inline const char *pms_s(const char *s) { return s ? s : ""; }

/* ONE PROJECT (4.0.0, CONTRACT D2): two copies of a stem may be ranked against each other, adopted
   or staged one over the other. Always for a stem that is not a family (`fam` 0); for a family stem
   only when both are proven and name the same owner/repo (any case). */
static inline int pms_same_project(int fam, const char *a, const char *b) {
    if (!fam) return 1;
    return a && b && a[0] && b[0] && pms_eq_ci(a, b);
}

/* A NOTE ONLY A PRESS OR AN ADOPTION WRITES. The boot's own `bundle` and `boot` notes never count:
   counted, a row with no bver (pms-installer) would keep the previous build's bundle for ever. */
static inline int pms_by_delivered(const char *by) {
    return by && (!strcmp(by, "pc") || !strcmp(by, "console") || !strcmp(by, "phone")
                  || !strcmp(by, "slot") || !strcmp(by, "self"));
}

/* Bytes somebody pressed for - the only PB_DIR copy the boot may carry into a slot (step 3). */
static inline int pms_by_press(const char *by) {
    return by && (!strcmp(by, "pc") || !strcmp(by, "console") || !strcmp(by, "phone"));
}

/* The note PB_DIR should carry is (tag, sha, by); 1 when the one there is anything else. */
static inline int pms_note_differs(const pms_note *n, const char *tag, const char *sha,
                                   const char *by) {
    if (!n) return 1;
    return strcmp(n->tag, pms_s(tag)) != 0 || !pms_sha_eq(n->sha, sha) || strcmp(n->by, pms_s(by)) != 0;
}

/* 1 when version a is newer than version b by rule V; never for "cannot tell". */
static inline int pms_newer(int (*ver_cmp)(const char *, const char *), const char *a,
                            const char *b) {
    return a && a[0] && b && b[0] && ver_cmp(a, b) == 1;
}

/* A TEST BUILD NAMED BY ITS DAY ("nightly-2026-12-04"): letters, one of - _ ., then 20YY-MM-DD and nothing after -
   payloads._DAY_NAME_RE and the page's phbHeldDay, character for character. Rule V reads that day as 2026.12.04, above
   every numbered release, so the project's v1.0.0 of a later day would read "older" than it for ever. The PC and the
   page rank such a name against a numbered one by the two release days (payloads.day_rank, phbDayRank); a boot has
   no release days. */
static inline int pms_day_named(const char *v) {
    const char *p = v ? v : "";
    int n = 0, i;
    while ((*p >= 'A' && *p <= 'Z') || (*p >= 'a' && *p <= 'z')) { p++; n++; }
    if (!n || (*p != '-' && *p != '_' && *p != '.')) return 0;
    p++;
    if (p[0] != '2' || p[1] != '0') return 0;
    for (i = 2; i < 10; i++) {                 /* (stops at the first character that does not fit, NUL included) */
        if (i == 4 || i == 7) { if (p[i] != '-') return 0; }
        else if (p[i] < '0' || p[i] > '9') return 0;
    }
    return p[10] == '\0';
}

/* TWO NAMES A BOOT MAY RANK FOR A SLOT (4.0.4): both named by a day, or neither. A day against a number is
   "cannot tell" here, as a word ("nightly") already is by rule V: a slot is never staged with a copy, nor adopted over
   one, that is "newer" only because a day reads as a big number. (Step 2a is left as it was: a press's delivery is kept
   either way, and a copy the boot itself named keeps what it kept.) */
static inline int pms_rankable(const char *a, const char *b) {
    return pms_day_named(a) == pms_day_named(b);
}

/* B4: CHOOSE PB_DIR's BYTES FOR ONE BUNDLED ROW, AND SAY WHAT TO WRITE. Returns out->action.
 *
 * Step 0 - our own build's parts (pms-installer) are always this build's.
 * Step 1 - name the file: a note naming these bytes, the journal / PAYLOAD_KNOWN, the bundle
 *          itself, a legacy note over other bytes; and whether a press delivered it, and whether
 *          it is the slot's copy (paired).
 * Step 2 - choose: a named file against the bundle by rule V (ties keep the file; "cannot tell"
 *          keeps what 3.99.4 kept), the winner against the slot (only a strictly newer slot that
 *          holds other bytes is adopted); an unnamed file that was delivered or paired is KEPT -
 *          an unknown version is never replaced by a guess; an unnamed file nobody delivered gets
 *          the bundle (but `only_copy` keeps it), which is then held against the slot exactly as the
 *          bundle is when there is no file at all.
 *          THE HAND-COPIED FILE GOES THROUGH 2b TOO. Read literally, B4 writes the bundle and
 *          stops; the next boot then names that bundle by bver, finds the slot newer and adopts
 *          it - two boots, two writes, and between them an autostart row would launch the older
 *          bundle from PB_DIR beside a newer slot. Holding the bundle against the slot at once
 *          gives the second boot's answer on the first.
 * Step 3 - a slot older than bytes a press delivered is staged; a copy the boot itself wrote or
 *          kept never changes a slot, so a new shop build never upgrades autoloaded payloads on
 *          its own.
 * ONE PROJECT PER COPY (4.0.0, CONTRACT D2), for a FAMILY stem only (a *_from given): a PB_DIR file
 *          of another project than the bundle is KEPT ("other-project") - never ranked against the
 *          bundle, never replaced by it; a file whose project cannot be proven is KEPT ("unproven");
 *          step 2b adopts a slot only of the winner's project and step 3 stages only into a slot of
 *          the same project. Without a *_from every answer is the one above, to the byte.
 * A NOTE THE BUILD'S OWN TABLE CONTRADICTS (4.0.4, table_v): a note that names the file's bytes but calls them NEWER
 *          than this build's tables do (table_v) is no name - step 1 takes table_v, the file is not "delivered", and a
 *          file that is kept gets its note rewritten by=boot. Measured on a 13.60 PS5: the WebKit autoloader
 *          installer's v0.8.4 bytes, noted v0.9.1-pre-8736bec by an older PC's press, were "file-newer" than the bundle
 *          at every boot and kept so - and every reader then saw the release's tag over other bytes.
 *          ...AND ONE THAT CALLS THEM OLDER (4.0.4): a note over bytes that are not the bundle's own, calling
 *          them older than table_v, is read as table_v too, whoever wrote it - a press (by pc, console or phone), the
 *          boot, an adoption (slot, self) or an older build's bundle. "The bundle's newer copy replaces such a file
 *          anyway" was wrong where the tables call the file newer than the bundle: a note v1.0 over bytes the tables call
 *          v1.2, with a v1.1 bundle, put v1.1 over v1.2 at the next boot, while the C1 readers already called the file
 *          v1.2 - and the rule is never a downgrade. Such a file is kept with its note left as it is: the C1 readers
 *          already take the tables' name over it, the next boot reads the same note to the same answer with nothing
 *          written (its second boot is its first), and a press's or an adoption's note keeps counting as delivered, as
 *          it did. The bundle's own bytes are read by their note as before (B4.2: "the note follows the catalogue").
 *          Without table_v every answer is the one above, to the byte.
 * A DAY AGAINST A NUMBER (4.0.4): a slot is adopted (steps 2 and 2b) or staged (step 3) only against a name
 *          of its own kind - both named by a day, or neither (pms_rankable). Read as numbers a day ranks above every
 *          numbered release, and a press's nightly-2026-12-04 was staged over a writable slot's later v1.0.0.
 */
static inline int pms_keep_decide(const pms_keep_in *in, pms_keep_out *out,
                                  int (*ver_cmp)(const char *, const char *)) {
    const char *file = pms_s(in->file_sha), *bsha = pms_s(in->bundle_sha);
    const char *bver = pms_s(in->bver), *known = pms_s(in->known_v);
    const char *slot = pms_s(in->slot_sha), *slot_v = pms_s(in->slot_v);
    const char *ffrom = pms_s(in->file_from), *bfrom = pms_s(in->bundle_from);
    const char *sfrom = pms_s(in->slot_from), *tv = pms_s(in->table_v);
    const pms_note *note = in->note;
    int have_file = pms_hex64_ok(file);
    int have_slot = pms_hex64_ok(slot);
    int note_names_file = note && have_file && pms_sha_eq(note->sha, file);
    int file_is_bundle = have_file && pms_sha_eq(file, bsha);
    /* (4.0.4) a note that calls the file's bytes newer than this build's own tables do names nothing */
    int mislabel = note_names_file && note->tag[0] && pms_newer(ver_cmp, note->tag, tv);
    /* (4.0.4) ...and a note that calls bytes other than the bundle's older than the tables do names them by the
       tables, whoever wrote it - still what it was (a press's delivery stays one), its note left as it is */
    int named_older = note_names_file && note->tag[0] && !file_is_bundle && pms_newer(ver_cmp, tv, note->tag);
    /* A FAMILY STEM is one the caller named a project for; every other stem passes "" three times. */
    int fam = ffrom[0] || bfrom[0] || sfrom[0];
    /* LEGACY = A NOTE THAT SAYS A VERSION BUT NAMES NO BYTES (no sha line). An empty note file,
       or one with nothing but a by= line, says nothing at all and is read as no note - 3.99.4
       kept a file only for a note with a tag, and an empty one here kept a hand-copied file
       for ever ("cannot-compare-legacy") where the same file with no note got the bundle. */
    int legacy = note && !pms_note_is_v2(note) && note->tag[0];
    const char *win_v = "", *win_sha = "", *win_from = "";   /* the winner, for step 2b */
    memset(out, 0, sizeof(*out));
    out->fv = "";
    out->why = "";
    out->pfrom = "";

    if (in->own_build) {                           /* step 0 */
        out->action = file_is_bundle ? PMS_KEEP_FILE : PMS_WRITE_BUNDLE;
        out->why = file_is_bundle ? "own-build" : "own-build-replaced";
        if (file_is_bundle) out->fv = bver;
        goto notes;
    }

    if (have_file) {                               /* step 1 */
        if (mislabel || named_older)                   out->fv = tv;
        else if (note_names_file && note->tag[0])      out->fv = note->tag;
        else if (known[0])                             out->fv = known;
        else if (file_is_bundle)                       out->fv = bver;
        else if (legacy)                               out->fv = note->tag;
        out->delivered = note_names_file && !mislabel && pms_by_delivered(note->by);
        out->paired = have_slot && pms_sha_eq(slot, file);
    }

    if (!have_file) {                              /* step 2: no file */
        /* A slot holding the bundle's own bytes is the bundle, whatever the journal calls it:
           adopted, its by=slot note would count as delivered and outlast a later real release
           of the name it was given (ties keep the file). D2: only a slot of the bundle's project. */
        if (have_slot && !pms_sha_eq(slot, bsha) && pms_newer(ver_cmp, slot_v, bver) && pms_rankable(slot_v, bver) &&
            pms_same_project(fam, sfrom, bfrom)) {
            out->action = PMS_ADOPT_SLOT; out->why = "no-file-slot-newer";
        } else {
            out->action = PMS_WRITE_BUNDLE; out->why = "no-file";
        }
        goto notes;
    }
    if (fam && !pms_same_project(fam, ffrom, bfrom)) {   /* D2: never ranked across projects */
        out->action = PMS_KEEP_FILE;
        if (!ffrom[0]) {                           /* nobody can say whose bytes these are */
            out->why = "unproven";
            goto notes;
        }
        out->why = "other-project";                /* the winner, held against its own project's slot */
        win_v = out->fv;
        win_sha = file;
        win_from = ffrom;
        goto step2b;
    }
    if (out->fv[0]) {                              /* step 2a: a named file against the bundle */
        int c = ver_cmp(out->fv, bver);
        int keep;
        if (c == 1)       { keep = 1; out->why = "file-newer"; }
        else if (c == 0)  { keep = 1; out->why = "file-same"; }
        else if (c == -1) { keep = 0; out->why = "bundle-newer"; }
        else if (out->delivered)  { keep = 1; out->why = "cannot-compare-delivered"; }
        else if (bver[0])         { keep = 0; out->why = "cannot-compare-bundle"; }
        else if (legacy && !file_is_bundle) { keep = 1; out->why = "cannot-compare-legacy"; }
        else                      { keep = 0; out->why = "cannot-compare-bundle"; }
        out->action = keep ? PMS_KEEP_FILE : PMS_WRITE_BUNDLE;
        win_v = keep ? out->fv : bver;
        win_sha = keep ? file : bsha;
        win_from = keep ? ffrom : bfrom;
    } else if (out->delivered || out->paired || in->only_copy) {   /* an unknown version is never replaced by a guess */
        out->action = PMS_KEEP_FILE;
        out->why = out->delivered ? "unknown-delivered" : out->paired ? "unknown-paired" : "unknown-only-copy";
        goto notes;
    } else {                                       /* copied by hand: the bundle */
        out->action = PMS_WRITE_BUNDLE;
        out->why = "unknown-by-hand";
        win_v = bver;
        win_sha = bsha;
        win_from = bfrom;
    }
step2b:
    /* step 2b: the winner against the slot - only a strictly newer slot is adopted.
       NEVER THE WINNER'S OWN BYTES. A slot holding exactly what PB_DIR keeps is not a newer copy,
       however it is named: A3 names a copy journal-first and step 1 names the file note-first,
       so the same sha can carry two names. "Adopting" it changed no byte, rewrote a press's
       note as by=slot and flipped the shown version on the boot after a stage (fuzz: 387 of
       6.51 million start states). D2: and only a slot of the winner's own project. */
    if (have_slot && slot_v[0] && !pms_sha_eq(slot, win_sha) && pms_newer(ver_cmp, slot_v, win_v) &&
        pms_rankable(slot_v, win_v) && pms_same_project(fam, sfrom, win_from)) {
        out->action = PMS_ADOPT_SLOT;
        out->why = "slot-newer";
    }

notes:
    if (out->action == PMS_KEEP_FILE) {
        out->pv = out->fv;
        out->ps = file;
        /* A NOTE THAT ALREADY NAMES THESE BYTES IS LEFT AS IT IS, so a press's by=pc|console|phone
           survives every boot. A legacy note (a tag, no sha line) is left too: rewriting it as
           by=boot would remove the very fact that kept the file, and the next boot would put the
           bundle back. Any other note - none, one that names other bytes, one that says nothing -
           is rewritten.
           WHO WROTE IT COUNTS ONLY WITH THE BYTES. A legacy note's `by` names no file ("v0.7.0\n\n
           by=pc" is a tag and a claim), so pby is "" and step 3 stages nothing from it: a slot is
           only ever given bytes a press is proven to have delivered.
           (4.0.4) A NOTE THE TABLE CONTRADICTS IS NOT LEFT: it is rewritten with the table's name, by=boot. */
        if (note_names_file && !mislabel) {
            out->pby = note->by;
        } else if (legacy) {
            out->pby = "";
        } else {
            out->write_note = 1;
            out->note_tag = out->fv; out->note_sha = file; out->note_by = "boot";
            out->pby = "boot";
        }
        out->pfrom = ffrom;
    } else if (out->action == PMS_WRITE_BUNDLE) {
        out->pv = bver; out->ps = bsha; out->pby = "bundle";
        out->write_bytes = !file_is_bundle;
        out->note_tag = bver; out->note_sha = bsha; out->note_by = "bundle";
        out->write_note = pms_note_differs(note, bver, bsha, "bundle");
        out->pfrom = bfrom;
    } else {                                       /* PMS_ADOPT_SLOT */
        out->pv = slot_v; out->ps = slot; out->pby = "slot";
        out->write_bytes = !(have_file && pms_sha_eq(file, slot));
        out->note_tag = slot_v; out->note_sha = slot; out->note_by = "slot";
        out->write_note = pms_note_differs(note, slot_v, slot, "slot");
        out->pfrom = sfrom;
    }
    if (!out->write_note) { out->note_tag = ""; out->note_sha = ""; out->note_by = ""; }

    /* step 3: reconcile the second copy, only with bytes a press delivered - and (D2) only into a
       slot of the same project: Payload Manager autoloads that slot, and a Kstuff-NG slot is never
       given kstuff-lite (or the other way round) by a boot */
    out->stage_slot = in->slot_writable && in->may_stage && !in->own_build && have_slot
                      && !pms_sha_eq(slot, out->ps) && slot_v[0] && out->pv[0]
                      && ver_cmp(slot_v, out->pv) == -1 && pms_rankable(slot_v, out->pv) && pms_by_press(out->pby)
                      && pms_same_project(fam, sfrom, out->pfrom);
    return out->action;
}

#endif /* PMS_KEEP_H */
