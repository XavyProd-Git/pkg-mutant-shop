#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: "/api/payloads/place" dropped from the PS5 route_changes_state EXACT list -> "route table: PS5 POST /api/payloads/place changes state"
# PERTURBED: pl_replace_other_asked honours replace_other=1 on any request (the g_post_req/pms_request_marked test removed) -> "place: replace_other=1 on a POST without X-PMS-Request changes nothing" (and the no-header and X-PMS-Request: 0 place cases; apply's own route check is test_pldmgr_c's)
# PERTURBED: handle_post's mark gate before apply/record/taken/step removed (if (0)) -> "apply: a POST without X-PMS-Request is refused (403 missing_request_header)" (and record/taken/step)
# PERTURBED: handle() made to answer GET /api/payloads/place -> "GET: the page's GET handler answers none of the marked or parameter routes"
# PERTURBED: "/api/payloads/handover" dropped from the PS5 route_changes_state EXACT list -> "route table: PS5 POST /api/payloads/handover changes state"
# PERTURBED: handover dropped from handle_post's mark gate -> "handover: a request with no header (what a GET-served route sees) is refused (403), nothing loaded, no row"
# PERTURBED: defer=1 honoured on any request (pl_defer_asked returns 1) -> "apply: defer=1 on a POST without X-PMS-Request leaves no deferred row" (and the other two request kinds)
# PERTURBED: handle() gains a GET alias /api/payloads/runonce calling pl_route_run_once -> "GET: the page's GET handler must call nothing that changes state for a marked route"
# PERTURBED: handle_post serves /api/payloads/handover above the gated block -> "POST: a marked route must be served by handle_post ONLY behind its mark gate"
# PERTURBED: handle() gains a GET alias /api/payloads/restartnow calling pl_restart_now("ftpsrv", 1, 0, 0, ...) -> "GET: the page's GET handler must call nothing that changes state for a marked route" (... it calls pl_restart_now)
# PERTURBED: pl_load_slot started on any request (its mark test removed) -> "load: the GET starts nothing it did not start before..."; never called -> "load: the marked POST is served..."
# PERTURBED: "/api/payloads/load" taken out of handle_post's gated block -> "load: a POST without X-PMS-Request is refused (403)..."; served above the gate -> "POST: a marked route must be served by handle_post ONLY behind its mark gate"
# PERTURBED: [this file] the probe path's buffer 160 bytes again, run from a temp folder of 187 characters -> "a path of this test does not fit its 160 bytes" (it was cut, and six checks read the wrong name)
# PERTURBED: pl_action_asked honours action=pack on any request (its g_post_req/pms_request_marked test -> `if (1)`) -> "apply: action=pack on a request with no header ..." (and the other two request kinds)
# PERTURBED: thumb_fill_start tests g_thumb_busy and then sets it (either console) -> "covers, PS5/PS4: ... eight askers at once, round 1: 8 sweep(s)..."; a sweep that got no thread keeps the claim -> "a sweep that got no thread kept the claim"; thumb_worker never gives it back -> "eight askers at once ... busy 1"
"""Gate (R14, CONTRACT D Tests 9): nothing a console changes is reachable without the page's own
mark, and nothing new rides on a GET.

THE RULE. Every state-changing console route is a POST carrying `X-PMS-Request: 1` and is listed in
route_changes_state (so the Sec-Fetch and opaque-origin gate holds it too); no new state-changing GET;
and a NEW PARAMETER that changes state on an EXISTING route is honoured only when the request is
`g_post_req && pms_request_marked(g_post_req)` - on a GET, or on a POST without the mark, it is
ignored. Browsers send no Sec-Fetch headers to a plain-http private address (measured, 3.99.4), so a
form, an <img> or another site's page could otherwise fire any of it.

WHAT IT RUNS (the real code, lifted out of ps5-app/onconsole/server.c by text and compiled in WSL,
on top of tools/test_pldmgr_c.py's payload-facts program):
  * route table   route_changes_state of BOTH consoles (the PS4's out of server_ps4.c), compiled and
                  asked for every route below that the console serves: each answers "changes state"
                  for a POST, and a read-only poll (the restart poll) answers that it does not;
  * the mark      handle_post's block for the payload routes, lifted whole and driven with no request
                  header (what a route served on a GET would see), with a POST without the mark, with
                  `X-PMS-Request: 0`, and with the mark: MARKED_ROUTES answer 403 missing_request_header
                  and write nothing until the mark is there;
  * parameters    PARAM_ROUTES' new parameters (4.0.0: replace_other on apply and place, D2): the
                  kstuff slot holds Kstuff-NG and kstuff-lite is sent - only a marked POST carrying
                  replace_other=1 replaces it; the same parameter with no mark, a mark of 0, or on a
                  route reached with no header changes nothing, and the mark without the parameter
                  replaces nothing either; (D6) defer=1 on apply leaves a deferred restart row only
                  on a marked POST; (E7.12) action=pack - with its pack= and item= - puts a data pack
                  in place (or leaves a pack row) only on a marked POST, and any other action= changes nothing;
  * new routes    (D4-D6) handover, run-once, pldmgr-handover and pldmgr-rollback answer 403 and
                  change nothing (no load, no row, the placed copy kept) until the mark is there;
  * the Run       (4.0.0) POST /api/payloads/load is a marked POST as well - 403 until the mark - and
                  with it starts a copy only Payload Manager holds; the GET of the same route, which Run
                  has always been, starts nothing it did not start before;
  * GET           the console's GET handler (handle) answers none of those routes;
  * covers        (4.0.0) what a GET does start: a page asks for a screenful of covers on as many connections,
                  and a cover with no small copy asks for the sweep that makes them all. Each console's own
                  thumb_worker and thumb_fill_start, asked by eight threads at once, run ONE sweep - the JPEG
                  encoder's tables are statics, so two at once write each other's covers (tools/thumb_harness.c).
The PS4's own dispatch of replace_other is tools/test_ps4_send_guards.py's; this gate holds its
route table.

    python tools/test_route_marks_c.py

PMS_ROUTE_MARKS_SERVER_C and PMS_ROUTE_MARKS_PS4_C point it at edited copies - for perturbation runs
only. Skips (exit 0, and says so) where WSL or its compiler is not there.
"""
import io
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

SRC = os.environ.get("PMS_ROUTE_MARKS_SERVER_C") or os.path.join(ROOT, "ps5-app", "onconsole", "server.c")
PS4_SRC = os.environ.get("PMS_ROUTE_MARKS_PS4_C") or os.path.join(ROOT, "ps4-app", "onconsole", "server_ps4.c")

import test_pldmgr_c as T                                       # noqa: E402
from ps4_sync_cheat_core import defn                            # noqa: E402

# Routes that change state and answer only a marked POST (handle_post's gate). 3.99.5's four api:2
# write routes, and (4.0.0, CONTRACT D4-D6) our shop's hand-over, the run-once of an installer, and
# Payload Manager's hand-over and rollback.
MARKED_ROUTES = ("/api/payloads/apply", "/api/payloads/record", "/api/payloads/taken", "/api/payloads/step",
                 "/api/payloads/handover", "/api/payloads/run-once", "/api/payloads/pldmgr-handover",
                 "/api/payloads/pldmgr-rollback")
# Existing routes and the NEW state-changing parameters 4.0.0 gives them (R14): replace_other (D2), and
# (D6) defer on apply; `action` is honoured for "pack" only, on a marked POST - any other value
# changes nothing.
PARAM_ROUTES = (("/api/payloads/apply", ("replace_other", "defer", "action")),
                ("/api/payloads/place", ("replace_other",)))
# 4.0.0: a route the GET handler answers too, whose POST does more - and only behind the mark.
BOTH_WAYS = "/api/payloads/load"
# A read-only poll: the positive control of the route table (it must answer "does not change state").
READ_ONLY = "/api/payloads/restarted"

# handle_post's block for the payload routes, lifted whole into a function of its own.
BLOCK_FIRST = 'if (!strcmp(path, "/api/payloads/apply") || !strcmp(path, "/api/payloads/record") ||'
BLOCK_LAST = 'pl_route_place(fd, rawpath);'
HELPERS_END = "/* ================= ONE PROJECT PER SLOT"

DRIVER = r'''
/* A PATH THIS TEST MAKES IS WHOLE, or the test says so and ends: cut short it named a file that is not
   there, and "nothing was written" was checked on the wrong name - green for a fault, or red for none. */
static void pathf(char *out, size_t osz, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int n = vsnprintf(out, osz, fmt, ap);
    va_end(ap);
    if (n > 0 && (size_t)n < osz) return;
    printf("FAIL: a path of this test does not fit its %d bytes (it needs %d) - run it from a shorter temp folder\n",
           (int)osz, n + 1);
    fflush(stdout);
    _exit(1);
}
/* the Run's own route, which handle_post hands a marked POST to: handle()'s block, lifted whole */
static void handle(int fd, const char *rawpath, const char *req) { (void)req; get_payloads_load(fd, rawpath); }
/* handle_post, for the payload routes: its own block, lifted whole - with the body the accept loop read */
static const char *g_post_body;
static void post_payload_routes(int fd, const char *rawpath) {
    const char *body = g_post_body;
    char path[1024];
    snprintf(path, sizeof(path), "%s", rawpath);
    char *qs = strchr(path, '?');
    if (qs) *qs = 0;
@@BLOCK@@
    (void)body;
    send_json(fd, "{\"ok\":false,\"error\":\"not supported on console\"}");
}
static const char *post(const char *req, const char *raw) {
    g_post_req = req;
    const char *r = route(post_payload_routes, raw);
    g_post_req = NULL;
    return r;
}
static const char *post_b(const char *req, const char *raw, const char *body) {
    g_post_body = body;
    const char *r = post(req, raw);
    g_post_body = NULL;
    return r;
}
static int defer_rows(void) {
    pthread_mutex_lock(&g_defer_lock); int n = g_defer_n; pthread_mutex_unlock(&g_defer_lock); return n;
}
static void defer_clear(void) { pthread_mutex_lock(&g_defer_lock); g_defer_n = 0; pthread_mutex_unlock(&g_defer_lock); }
/* a record the 4.0.0 routes start, ended (they run on a worker) */
static void rs_settle(void) {
    for (int i = 0; i < 500; i++) {
        pthread_mutex_lock(&g_rs_lock); int b = g_rs_busy; pthread_mutex_unlock(&g_rs_lock);
        if (!b) return;
        usleep(20000);
    }
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    char p[900], sp[900], pb[900], inc[900], src[900], rq[1600], v[900];
    const char *r;
    mkdirs(PB_DIR); mkdirs(TAKEN_DIR);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/local", ROOTDIR); mkdirs(p);
    snprintf(p, sizeof(p), "%s/data/pldmgr/payloads/.layout", ROOTDIR); put(p, "2\n");
    {
        int ls = socket(AF_INET, SOCK_STREAM, 0), one = 1;
        setsockopt(ls, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one));
        struct sockaddr_in a; memset(&a, 0, sizeof(a));
        a.sin_family = AF_INET; a.sin_addr.s_addr = htonl(0x7f000001);
        bind(ls, (struct sockaddr *)&a, sizeof(a)); listen(ls, 16);
        socklen_t al = sizeof(a); getsockname(ls, (struct sockaddr *)&a, &al);
        g_pm_port = ntohs(a.sin_port);
        static int lsv; lsv = ls;
        pthread_t t; pthread_create(&t, NULL, pm_thread, &lsv); pthread_detach(t);
    }

    /* ---- the route table, both consoles ---- */
@@TABLE@@

    /* ---- MARKED_ROUTES: 403 and nothing written, until the mark ---- */
    static const char *const REQS[3] = { NULL, REQ_UNMARKED, REQ_MARK0 };
    static const char *const REQN[3] = { "a request with no header (what a GET-served route sees)",
                                         "a POST without X-PMS-Request", "a POST with X-PMS-Request: 0" };
    for (int k = 0; k < 3; k++) {
        char what[300];
        pathf(p, sizeof(p), "%s/apply-probe.elf", PB_DIR); put_hex(p, HEX_KS_LITE112);
        r = post(REQS[k], "/api/payloads/apply?name=apply-probe.elf&tag=v9&by=pc");
        snprintf(what, sizeof(what), "apply: %s is refused (403 missing_request_header), nothing noted", REQN[k]);
        pathf(v, sizeof(v), "%s/.apply-probe.ver", PB_DIR);
        ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header") && !exists(v), what);
        r = post(REQS[k], "/api/payloads/record?sha=" SHA_X_UNK "&tag=r-probe&name=rprobe.elf&by=pc");
        snprintf(what, sizeof(what), "record: %s is refused, no journal line", REQN[k]);
        ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header") && !pl_journal_name(SHA_X_UNK, v, sizeof(v)), what);
        r = post(REQS[k], "/api/payloads/taken?tid=PPSA00777&tag=t-probe&by=console");
        snprintf(what, sizeof(what), "taken: %s is refused, no TAKEN note", REQN[k]);
        pathf(v, sizeof(v), "%s/.ppsa00777.ver", TAKEN_DIR);
        ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header") && !exists(v), what);
        r = post(REQS[k], "/api/payloads/step?job=1&k=install&state=done");
        snprintf(what, sizeof(what), "step: %s is refused", REQN[k]);
        ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header"), what);
    }
    /* the positive control: with the mark the same requests go through */
    r = post(REQ_MARKED, "/api/payloads/record?sha=" SHA_X_UNK "&tag=r-probe&name=rprobe.elf&by=pc");
    ok(has(r, "\"ok\":true") && pl_journal_name(SHA_X_UNK, v, sizeof(v)) && !strcmp(v, "r-probe"),
       "record: the marked POST is served (the gate is the mark, not the route)");
    r = post(REQ_MARKED, "/api/payloads/taken?tid=PPSA00777&tag=t-probe&by=console");
    pathf(v, sizeof(v), "%s/.ppsa00777.ver", TAKEN_DIR);
    ok(has(r, "\"ok\":true") && exists(v), "taken: ...and so is this one");
    r = post(REQ_MARKED, "/api/payloads/apply?name=apply-probe.elf&tag=v9&by=pc");
    pathf(v, sizeof(v), "%s/.apply-probe.ver", PB_DIR);
    ok(!strcmp(g_status, "200 OK") && exists(v), "apply: ...and this one");

    /* ---- 4.0.0: the Run as a marked POST - 403 and nothing started, until the mark ---- */
    {
        char slot_l[900];
        static const char *const FN[5] = { "shadowmountplus.elf", "ftpsrv.elf", "pms-installer.elf", "kstuff.elf", "ps4mount.elf" };
        for (int i = 0; i < 5; i++) { PAYLOAD_BUNDLE[i].name = FN[i]; PAYLOAD_BUNDLE[i].filename = FN[i]; }
        slot("leoload", "leoload.elf", HEX_X_UNK);              /* only Payload Manager holds it */
        slot_path("leoload", "leoload.elf", slot_l, sizeof(slot_l));
        int loads0 = g_loads;
        for (int k = 0; k < 3; k++) {
            char what[300];
            r = post(REQS[k], "/api/payloads/load?name=leoload.elf");
            snprintf(what, sizeof(what), "load: %s is refused (403), nothing started", REQN[k]);
            ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header") && g_loads == loads0, what);
        }
        g_post_req = NULL;
        r = route(get_payloads_load, "/api/payloads/load?name=leoload.elf");
        ok(has(r, "This console does not have that one.") && g_loads == loads0,
           "load: the GET starts nothing it did not start before - a copy only Payload Manager holds is not its own");
        r = post(REQ_MARKED, "/api/payloads/load?name=leoload.elf");
        ok(!strcmp(g_status, "200 OK") && has(r, "\"ok\":true") && g_loads == loads0 + 1 && !strcmp(g_lastload, slot_l),
           "load: the marked POST is served - that copy started (the positive control)");
        proc_clear(); pm_flush();
    }

    /* ---- 4.0.0 (D4-D6): the four new routes - 403 and nothing changed, until the mark ---- */
    {
        char slot_ours[900], slot_wk[900], self_dir[900], placed_f[900];
        slot("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", HEX_OURS_NEW);
        slot_path("pkg-mutant-shop", "PKG-MUTANT-SHOP.elf", slot_ours, sizeof(slot_ours));
        slot("wkinst", "wkinst.elf", HEX_WK_A);
        slot_path("wkinst", "wkinst.elf", slot_wk, sizeof(slot_wk));
        snprintf(self_dir, sizeof(self_dir), "%s/data/pldmgr/payloads/pldmgr", ROOTDIR); mkdirs(self_dir);
        snprintf(placed_f, sizeof(placed_f), "%s/pldmgr_v0.6.5.elf", self_dir); put_hex(placed_f, HEX_PM_065);
        pldmgr_placed_write(placed_f, SHA_PM_065, "0.6.5", "");
        static const char *const B_HO = "{\"name\": \"PKG-MUTANT-SHOP.elf\", \"sha\": \"" SHA_OURS_NEW "\"}";
        static const char *const B_RO = "{\"stem\": \"wkinst\", \"sha\": \"" SHA_WK_A "\"}";
        g_power_working = 1; g_elfldr_port = 1;          /* elfldr silent: a marked Payload Manager hand-over is refused by its gate */
        for (int k = 0; k < 3; k++) {
            char what[300];
            int loads0 = g_loads;
            r = post_b(REQS[k], "/api/payloads/handover", B_HO);
            snprintf(what, sizeof(what), "handover: %s is refused (403), nothing loaded, no row", REQN[k]);
            ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header") && g_loads == loads0 &&
               defer_rows() == 0, what);
            r = post_b(REQS[k], "/api/payloads/run-once", B_RO);
            snprintf(what, sizeof(what), "run-once: %s is refused (403), nothing started", REQN[k]);
            ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header") && g_loads == loads0, what);
            r = post(REQS[k], "/api/payloads/pldmgr-handover");
            snprintf(what, sizeof(what), "pldmgr-handover: %s is refused (403)", REQN[k]);
            ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header"), what);
            r = post(REQS[k], "/api/payloads/pldmgr-rollback");
            snprintf(what, sizeof(what), "pldmgr-rollback: %s is refused (403), the placed copy kept", REQN[k]);
            ok(!strcmp(g_status, "403 Forbidden") && has(r, "missing_request_header") && exists(placed_f), what);
        }
        /* the positive controls: with the mark each route is served */
        int loads1 = g_loads;
        r = post_b(REQ_MARKED, "/api/payloads/handover", B_HO);
        rs_settle();
        ok(!strcmp(g_status, "200 OK") && has(r, "\"rid\":") && g_loads == loads1 + 1 && !strcmp(g_lastload, slot_ours),
           "handover: the marked POST is served - our new build loaded through Payload Manager");
        r = post_b(REQ_MARKED, "/api/payloads/run-once", B_RO);
        ok(!strcmp(g_status, "200 OK") && has(r, "\"ran\":true") && g_loads == loads1 + 2 && !strcmp(g_lastload, slot_wk),
           "run-once: ...and so is this one - the installer ran once");
        r = post(REQ_MARKED, "/api/payloads/pldmgr-handover");
        ok(strcmp(g_status, "403 Forbidden") && has(r, "elfldr-silent"),
           "pldmgr-handover: ...and this one reaches its own gates (elfldr silent here)");
        r = post(REQ_MARKED, "/api/payloads/pldmgr-rollback");
        ok(!strcmp(g_status, "200 OK") && has(r, "\"removed\":true") && !exists(placed_f),
           "pldmgr-rollback: ...and this one - the placed copy removed");
        proc_clear(); pm_flush();
    }

    /* ---- the new parameter on apply (D6): defer=1 only on a marked POST ---- */
    {
        snprintf(p, sizeof(p), "%s/shadowmountplus.elf", PB_DIR); put_hex(p, HEX_NEW_SMP);
        slot("shadowmountplus", "shadowmountplus.elf", HEX_OLD_SMP);
        proc_clear(); proc_add("shadowmountplus.elf", 104); pm_flush();
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");          /* a game holds the restart back */
        static const char *const DREQ[3] = { NULL, REQ_UNMARKED, REQ_MARK0 };
        for (int k = 0; k < 3; k++) {
            char what[300];
            defer_clear();
            g_post_req = DREQ[k];                 /* the route itself, as if handle_post had let it through */
            r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&defer=1");
            g_post_req = NULL;
            snprintf(what, sizeof(what), "apply: defer=1 on %s leaves no deferred row", REQN[k]);
            ok(defer_rows() == 0 && !has(r, "\"deferred\":true"), what);
        }
        defer_clear();
        g_post_req = REQ_MARKED;
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&action=run-once");
        ok(defer_rows() == 0, "apply: an action this build does not take (run-once) changes nothing, marked or not");
        r = route(pl_route_apply, "/api/payloads/apply?name=shadowmountplus.elf&tag=1.1&by=pc&restart=1&defer=1");
        g_post_req = NULL;
        ok(defer_rows() == 1 && has(r, "\"deferred\":true"),
           "apply: defer=1 on a marked POST leaves the deferred restart row (the positive control)");
        defer_clear();
        g_fake_tid[0] = 0;
        proc_clear(); pm_flush();
    }

    /* ---- (4.0.0, E7.12 + D6) action=pack on apply - and its `pack` and `item` - only on a marked POST ---- */
    {
        char pkd[900], z[900], app[900], hx[72] = {0}, rqp[1400];
        snprintf(pkd, sizeof(pkd), "%s", PL_PACK_DIR); mkdirs(pkd);
        snprintf(z, sizeof(z), "%s/rm-pack.zip", pkd); put(z, "PK - a pack's download");
        sha256_file(z, hx, sizeof(hx));
        snprintf(app, sizeof(app), "%s/data/prosperoeden", ROOTDIR); mkdirs(app);     /* its app is installed */
        snprintf(g_fake_tid, sizeof(g_fake_tid), "PPSA01234");     /* the app runs: a marked request waits as a row */
        snprintf(rqp, sizeof(rqp), "/api/payloads/apply?action=pack&name=rm-pack.zip&sha=%s"
                                   "&pack=switch-ui:/data/prosperoeden/launchers/switch-ui&item=rmpack", hx);
        static const char *const AREQ[3] = { NULL, REQ_UNMARKED, REQ_MARK0 };
        int jid = g_job.id;
        for (int k = 0; k < 3; k++) {
            char what[300];
            defer_clear();
            g_post_req = AREQ[k];               /* the route itself, as if handle_post had let it through */
            r = route(pl_route_apply, rqp);
            g_post_req = NULL;
            snprintf(what, sizeof(what), "apply: action=pack on %s changes nothing - no pack row, no job, the zip kept", REQN[k]);
            ok(defer_rows() == 0 && g_job.id == jid && exists(z) && !has(r, "\"deferred\":true") && !has(r, "\"started\""), what);
        }
        g_post_req = REQ_MARKED;
        r = route(pl_route_apply, rqp);
        g_post_req = NULL;
        ok(defer_rows() == 1 && has(r, "\"deferred\":true") && has(r, "\"why\":\"game-running\""),
           "apply: action=pack on a marked POST is honoured (the positive control: its app runs, so it waits as a pack row)");
        defer_clear();
        g_fake_tid[0] = 0;
        unlink(z);
    }

    /* ---- PARAM_ROUTES: replace_other (D2) only on a marked POST ---- */
    slot_path("kstuff", "kstuff.elf", sp, sizeof(sp));
    snprintf(pb, sizeof(pb), "%s/kstuff.elf", PB_DIR);
    snprintf(inc, sizeof(inc), "%s/uploads/.incoming", SHOP_DATA_DIR); mkdirs(inc);
    snprintf(src, sizeof(src), "%s/rm-up.elf", inc);
    static const char *const PREQ[4] = { NULL, REQ_UNMARKED, REQ_MARK0, REQ_MARKED };
    static const char *const PREQN[4] = { "with no request header (what a GET-served route sees)",
                                          "on a POST without X-PMS-Request", "on a POST with X-PMS-Request: 0",
                                          "on a marked POST" };
    for (int route_k = 0; route_k < 2; route_k++) {
        for (int k = 0; k < 5; k++) {
            /* k 0-3: replace_other=1 under each request; k 4: the mark without the parameter */
            const char *req = k < 4 ? PREQ[k] : REQ_MARKED;
            const char *param = k < 4 ? "&replace_other=1" : "";
            slot("kstuff", "kstuff.elf", HEX_KS_NG100);
            put_hex(pb, HEX_KS_LITE112);
            put_hex(src, HEX_KS_LITE112);
            if (route_k == 0)
                snprintf(rq, sizeof(rq), "/api/payloads/apply?name=kstuff.elf&tag=v1.12&by=pc&sha=%s%s", SHA_KS_LITE112, param);
            else
                snprintf(rq, sizeof(rq), "/api/payloads/place?src=%s&name=kstuff.elf&tag=v1.12%s", src, param);
            r = post(req, rq);
            int replaced = file_is(sp, HEX_KS_LITE112), kept = file_is(sp, HEX_KS_NG100);
            char what[400];
            if (k == 3) {
                snprintf(what, sizeof(what), "%s: replace_other=1 %s replaces the other project's copy",
                         route_k ? "place" : "apply", PREQN[k]);
                ok(!strcmp(g_status, "200 OK") && replaced, what);
            } else if (k == 4) {
                snprintf(what, sizeof(what), "%s: the mark without replace_other replaces nothing (409 slot-other-project)",
                         route_k ? "place" : "apply");
                ok(!strcmp(g_status, "409 Conflict") && has(r, "slot-other-project") && kept, what);
            } else {
                snprintf(what, sizeof(what), "%s: replace_other=1 %s changes nothing", route_k ? "place" : "apply", PREQN[k]);
                /* apply is refused at handle_post's gate (403); place reaches its route, which ignores
                   the parameter and refuses the stage (409) */
                ok(kept && !replaced &&
                   (route_k == 0 ? has(r, "missing_request_header") : has(r, "slot-other-project")), what);
            }
        }
    }
    printf("%d check(s), %d failure(s)\n", checks, fails);
    return fails ? 1 : 0;
}
'''


def lift_block(lines):
    """handle_post's payload-route block, from its first `if` to the place route's closing brace."""
    hp = defn(lines, "handle_post")
    if hp is None:
        return None, "handle_post was not found in server.c"
    hl = hp.split("\n")
    first = [i for i, l in enumerate(hl) if l.strip().startswith(BLOCK_FIRST)]
    if len(first) != 1:
        return None, "handle_post's payload-route block was not found (or found twice) - %d" % len(first)
    last = [j for j in range(first[0], len(hl)) if hl[j].strip() == BLOCK_LAST]
    if not last or last[0] + 2 >= len(hl) or hl[last[0] + 1].strip() != "return;" or hl[last[0] + 2].strip() != "}":
        return None, "the place route does not end handle_post's payload-route block the way this test reads it"
    return "\n".join(hl[first[0]:last[0] + 3]), ""


def table_code(ps5_lines, ps4_lines):
    """route_changes_state of both consoles as rcs_ps5 / rcs_ps4, and the checks that ask them."""
    parts, checks = [], []
    for name, lines in (("ps5", ps5_lines), ("ps4", ps4_lines)):
        t = defn(lines, "route_changes_state")
        if t is None:
            return None, None, "route_changes_state was not found in the %s source" % name.upper()
        parts.append(re.sub(r"\broute_changes_state\b", "rcs_" + name, t))
    ps4_text = "\n".join(ps4_lines)
    rcs4 = defn(ps4_lines, "route_changes_state") or ""
    served4 = ps4_text.replace(rcs4, "")
    routes = list(MARKED_ROUTES) + [r for r, _ in PARAM_ROUTES] + [BOTH_WAYS]
    seen = []
    for r in routes:
        if r in seen:
            continue
        seen.append(r)
        checks.append('ok(rcs_ps5("%s?x=1", 1) == 1, "route table: PS5 POST %s changes state");' % (r, r))
        # the PS4 is held to it for every route it serves today
        if ('"%s"' % r) in served4:
            checks.append('ok(rcs_ps4("%s?x=1", 1) == 1, "route table: PS4 POST %s changes state");' % (r, r))
    checks.append('ok(rcs_ps5("%s?id=1", 0) == 0 && rcs_ps4("%s?id=1", 0) == 0, '
                  '"route table: the read-only restart poll is listed by neither console (the positive control)");'
                  % (READ_ONLY, READ_ONLY))
    return "\n\n".join(parts), "\n    ".join(checks), ""


# what a state-changing route does, by the functions that do it: the GET handler calls
# none of them - under any route name (a new alias such as /api/payloads/runonce is a new state-changing GET)
STATE_CALLS = ("pl_route_handover", "pl_route_run_once", "pl_route_pldmgr_handover", "pl_route_pldmgr_rollback",
               "pl_route_apply", "pl_route_record", "pl_route_taken", "pl_route_step", "pl_route_place",
               "pl_defer_add_for", "pl_run_once_now", "pl_shop_handover_start", "pl_stage_pldmgr_self",
               "pl_apply_pldmgr", "pl_spawn",
               # the restart worker every restart path goes through, and what it starts with
               # or sends - the most damaging thing a GET could reach - and the deferred table's own writers
               "pl_restart_now", "pl_restart_do", "pl_rs_begin", "pl_rs_begin_ex", "pl_rs_take_lane", "pm_send",
               "pl_defer_tick", "pl_defer_drop_stem", "pl_pldmgr_handover_do", "pl_elfldr_send",
               # (E7.12 + D6) the data pack: what places it, what makes its row, what removes its zip
               "pl_apply_pack", "pl_pack_job_start", "pl_defer_add_pack", "pl_defer_add_ex", "pl_pack_forget")
# each marked route's path and handler, as handle_post serves it - only inside the
# block whose mark gate this test drives
MARKED_CALLS = {"/api/payloads/apply": "pl_route_apply", "/api/payloads/record": "pl_route_record",
                "/api/payloads/taken": "pl_route_taken", "/api/payloads/step": "pl_route_step",
                "/api/payloads/handover": "pl_route_handover", "/api/payloads/run-once": "pl_route_run_once",
                "/api/payloads/pldmgr-handover": "pl_route_pldmgr_handover",
                "/api/payloads/pldmgr-rollback": "pl_route_pldmgr_rollback"}
# ...and the Run's: its path in handle_post is the gated block's alone (handle() itself is handed other routes)
MARKED_PATHS = (BOTH_WAYS,)


def _nc(s):
    return re.sub(r"/\*.*?\*/", "", s or "", flags=re.S)


def get_handler_check(text):
    """The GET handler (handle) answers none of the marked or parameter routes, and calls none of the
    functions that change state for them; the read-only load route it does answer is the control that the
    right function was read."""
    hg = text.split("static void handle(int fd, const char *rawpath, const char *req) {", 1)
    hg = hg[1].split("\n}\n", 1)[0] if len(hg) == 2 else ""
    if not hg or '"/api/payloads/load"' not in hg:
        return ["GET: the GET handler (handle) was not found where this test reads it"]
    bad = [r for r in list(MARKED_ROUTES) + [r for r, _ in PARAM_ROUTES] if ('"%s"' % r) in hg]
    if bad:
        return ["GET: the page's GET handler answers none of the marked or parameter routes - it answers %s"
                % ", ".join(bad)]
    hc = _nc(hg)
    calls = [f for f in STATE_CALLS if re.search(r"\b%s\s*\(" % f, hc)]
    if calls:
        return ["GET: the page's GET handler must call nothing that changes state for a marked route (R14) - "
                "it calls %s" % ", ".join(calls)]
    return []


def post_handler_check(lines, block):
    """handle_post serves each marked route only inside the block whose mark gate this test drives: every
    occurrence of its path and of its handler's call in handle_post is one of the block's (gates F1)."""
    hp = _nc(defn(lines, "handle_post") or "")
    bk = _nc(block)
    if not hp or not bk:
        return ["POST: handle_post was not found where this test reads it"]
    bad = []
    for route, fn in sorted(MARKED_CALLS.items()):
        lit = '"%s"' % route
        call = r"\b%s\s*\(" % fn
        n_hp, n_bk = hp.count(lit), bk.count(lit)
        c_hp, c_bk = len(re.findall(call, hp)), len(re.findall(call, bk))
        if n_bk < 1 or c_bk < 1 or n_hp != n_bk or c_hp != c_bk:
            bad.append("%s (path %d in handle_post, %d in the gated block; %s() %d and %d)" % (route, n_hp, n_bk, fn,
                                                                                            c_hp, c_bk))
    for route in MARKED_PATHS:
        n_hp, n_bk = hp.count('"%s"' % route), bk.count('"%s"' % route)
        if n_bk < 1 or n_hp != n_bk:
            bad.append("%s (path %d in handle_post, %d in the gated block)" % (route, n_hp, n_bk))
    if bad:
        return ["POST: a marked route must be served by handle_post ONLY behind its mark gate (R14) - %s"
                % "; ".join(bad)]
    return []


def cover_sweep_check(work, consoles):
    """Each console's thumb_worker and thumb_fill_start, as they are in its server, asked by eight threads at
    once: (faults, what the last good one said)."""
    bad, said = [], ""
    for name, lines in consoles:
        parts = [defn(lines, fn) for fn in ("thumb_worker", "thumb_fill_start")]
        if None in parts:
            bad.append("covers: thumb_worker or thumb_fill_start was not found in the %s source" % name)
            continue
        inc, root = os.path.join(work, "sweep-%s.inc" % name), os.path.join(work, "covers-" + name)
        io.open(inc, "w", encoding="utf-8", newline="\n").write("\n\n".join(parts) + "\n")
        os.makedirs(root)
        rc, out = T.run_c(work, "sweep-%s.c" % name, '#define SHOP_DATA_DIR ROOTDIR\n#define THUMB_SWEEP_INC "%s"\n'
                          '#include "%s"\n' % (T.wsl_path(inc), T.wsl_path(os.path.join(HERE, "thumb_harness.c"))), root)
        if rc != 0 or "never two at once" not in out:
            bad.append("covers, %s: the library's covers are made by one sweep at a time - %s" % (name, out[-1500:]))
        else:
            said = out
    return bad, said


def main():
    print("test_route_marks_c")
    if not shutil.which("wsl"):
        print("SKIP: no WSL here - this gate compiles the payload's POSIX code there")
        return 0
    for f in (SRC, PS4_SRC):
        if not os.path.exists(f):
            print("  FAIL: %s is missing" % f)
            return 1
    text = io.open(SRC, encoding="utf-8", errors="replace").read()
    lines = text.split("\n")
    ps4_lines = io.open(PS4_SRC, encoding="utf-8", errors="replace").read().split("\n")
    bad = get_handler_check(text)
    block, why = lift_block(lines)
    if block is None:
        print("  FAIL: " + why)
        return 1
    bad += post_handler_check(lines, block)
    tcode, tchecks, why = table_code(lines, ps4_lines)
    if tcode is None:
        print("  FAIL: " + why)
        return 1
    # tools/test_pldmgr_c.py's payload-facts program, read from THIS source (a perturbation run edits it)
    body2, why = T.program2(text, lines)
    if body2 is None:
        print("  FAIL: " + why)
        return 1
    load2, why = T.load_route(text)
    if load2 is None:
        print("  FAIL: " + why)
        return 1
    helpers = T.DRIVER2.split(HELPERS_END)
    if len(helpers) != 2:
        print("  FAIL: tools/test_pldmgr_c.py's driver no longer has the helpers this test reuses")
        return 1
    driver = DRIVER.replace("@@BLOCK@@", block).replace("@@TABLE@@", "    " + tchecks)
    prog = T.PRELUDE + T.prelude2() + "\n" + body2 + "\n" + load2 + "\n" + tcode + "\n" + helpers[0] + driver
    work = tempfile.mkdtemp(prefix="pms-rm-")
    try:
        root = os.path.join(work, "root")
        os.makedirs(os.path.join(root, "data"))
        rc, out = T.run_c(work, "rm.c", prog, root)
        if "command not found" in out and "cc" in out:
            print("SKIP: WSL has no C compiler")
            return 0
        last = out.splitlines()[-1] if out else ""
        if rc != 0 or "0 failure(s)" not in last:
            bad.append("the marks:\n    " + out[-4000:].replace("\n", "\n    "))
        sbad, sweeps = cover_sweep_check(work, (("PS5", lines), ("PS4", ps4_lines)))
        bad += sbad
    finally:
        shutil.rmtree(work, ignore_errors=True)
    for b in bad:
        print("  FAIL " + b)
    if bad:
        print("test_route_marks_c: FAIL (%d)" % len(bad))
        return 1
    print("  %s - routes %s marked, %s with new parameters (%s), both consoles' route tables, and the GET "
          "handler" % (last, len(MARKED_ROUTES) + 1, len(PARAM_ROUTES),
                       ", ".join("%s %s" % (r.rsplit("/", 1)[1], "+".join(ps)) for r, ps in PARAM_ROUTES)))
    print("  covers: each console's own sweep, asked by eight threads at once - " + sweeps)
    print("test_route_marks_c: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
