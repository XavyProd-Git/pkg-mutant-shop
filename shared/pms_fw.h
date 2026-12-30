/* pms_fw.h - WHICH FIRMWARE A CONSOLE IS ON, AND WHETHER A BUILD'S RANGE TAKES IT (4.0.2).
 *
 * A PS5 on 14.42 runs builds made for 14.xx, and a build made for 13.60 and below does nothing there - or,
 * for kstuff, worse: Kstuff-NG v1.06 publishes kstuff.elf (13.60 and below) and kstuff-14xx.elf (14.00 to
 * 14.42), and neither checks that it is on the right firmware. So every lane asks the same two questions,
 * and answers them by ONE RULE written three times: companion/payloads.py (fw_parse, fw_in), the page
 * (phbFwParse, phbFwIn) and this header, for both consoles. tools/test_fw_rule.py runs every case of
 * tools/fixtures/fw_cases.json through all three; a case one of them answers differently is red.
 *
 *   A FIRMWARE is major*100+minor - 1442 for 14.42. The console says it as a BCD word, 0x14420001 on
 *   14.42: the high byte is the major, the next the minor, and the low half is not always zero - it is
 *   never read. -1 is "no firmware" (not known, or not one).
 *   A RANGE is comma-separated spans: "a-b", "-b" (up to b), "a-" (from a), or one firmware "a", each end
 *   "M.mm" or "MM.mm" with a major of 1 or more; spaces, tabs and line ends around a part are ignored.
 *   A range that is NULL, empty or cannot be read says nothing - it is never "every firmware".
 *
 * Pure functions: no libc, no allocation, no state. Which build an entry has for a firmware (its
 * `variants`) and where a build's range comes from (known-versions.json, `fw_since`) are the PC's and
 * the page's business; a console is handed the ranges in its generated tables and asks this header.
 */
#ifndef PMS_FW_H
#define PMS_FW_H

#include <stddef.h>

/* The console's BCD word -> major*100+minor; -1 when it is no firmware (a nibble above 9, a major of 0). */
static inline int pms_fw_from_bcd(unsigned int bcd) {
    unsigned int hi = (bcd >> 24) & 0xFFu, lo = (bcd >> 16) & 0xFFu;
    int major, minor;
    if ((hi >> 4) > 9u || (hi & 15u) > 9u || (lo >> 4) > 9u || (lo & 15u) > 9u) return -1;
    major = (int)((hi >> 4) * 10u + (hi & 15u));
    minor = (int)((lo >> 4) * 10u + (lo & 15u));
    return major >= 1 ? major * 100 + minor : -1;
}

static inline int pms_fw_ws(char c) { return c == ' ' || c == '\t' || c == '\r' || c == '\n'; }

/* One end of a span: exactly [0-9]{1,2} "." [0-9]{2}, a major of 1 or more; -1 otherwise. */
static inline int pms_fw_end(const char *s, size_t n) {
    size_t i = 0;
    int major = 0;
    while (i < n && i < 3 && s[i] >= '0' && s[i] <= '9') { major = major * 10 + (s[i] - '0'); i++; }
    if (i == 0 || i > 2 || i + 3 != n || s[i] != '.') return -1;
    if (s[i + 1] < '0' || s[i + 1] > '9' || s[i + 2] < '0' || s[i + 2] > '9') return -1;
    return major >= 1 ? major * 100 + (s[i + 1] - '0') * 10 + (s[i + 2] - '0') : -1;
}

/* A firmware said as text -> major*100+minor: "14.42", "14.42.01" (the third part is not read) or the
   console's word as "0x14420001". -1 for anything else, NULL included - not "1442", not a major of 0. */
static inline int pms_fw_parse(const char *s) {
    size_t n = 0, i = 0;
    int major = 0, minor;
    if (!s) return -1;
    while (pms_fw_ws(*s)) s++;
    while (s[n]) n++;
    while (n && pms_fw_ws(s[n - 1])) n--;
    if (n >= 3 && s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) {
        unsigned int v = 0;
        if (n - 2 > 8) return -1;
        for (i = 2; i < n; i++) {
            char c = s[i];
            unsigned int d;
            if (c >= '0' && c <= '9') d = (unsigned int)(c - '0');
            else if (c >= 'a' && c <= 'f') d = (unsigned int)(c - 'a' + 10);
            else if (c >= 'A' && c <= 'F') d = (unsigned int)(c - 'A' + 10);
            else return -1;
            v = (v << 4) | d;
        }
        return pms_fw_from_bcd(v);
    }
    while (i < n && i < 3 && s[i] >= '0' && s[i] <= '9') { major = major * 10 + (s[i] - '0'); i++; }
    if (i == 0 || i > 2 || i >= n || s[i] != '.') return -1;
    i++;
    if (i + 2 > n || s[i] < '0' || s[i] > '9' || s[i + 1] < '0' || s[i + 1] > '9') return -1;
    minor = (s[i] - '0') * 10 + (s[i + 1] - '0');
    i += 2;
    if (i < n) {
        if (s[i] != '.' || i + 1 >= n) return -1;
        for (i++; i < n; i++)
            if (s[i] < '0' || s[i] > '9') return -1;
    }
    return major >= 1 ? major * 100 + minor : -1;
}

/* Is firmware `fw` (major*100+minor) in `range`? 1 it is, 0 it is not, -1 unknown: the range is NULL,
   empty or cannot be read anywhere in it - one bad span makes the whole range say nothing, also after a
   span that took the firmware - or `fw` is no firmware (outside 1.00..99.99). */
static inline int pms_fw_in(const char *range, int fw) {
    size_t n = 0, b, e, at;
    int hit = 0;
    if (!range || fw < 100 || fw > 9999) return -1;
    while (pms_fw_ws(*range)) range++;
    while (range[n]) n++;
    while (n && pms_fw_ws(range[n - 1])) n--;
    if (!n) return -1;
    for (b = 0; b <= n; b = e + 1) {
        size_t pb, pe, dash = (size_t)-1;
        int lo, hi;
        for (e = b; e < n && range[e] != ','; e++) {}
        pb = b;
        pe = e;
        while (pb < pe && pms_fw_ws(range[pb])) pb++;
        while (pe > pb && pms_fw_ws(range[pe - 1])) pe--;
        if (pb == pe) return -1;
        for (at = pb; at < pe; at++)
            if (range[at] == '-') { dash = at; break; }
        if (dash != (size_t)-1) {
            size_t ab = pb, ae = dash, cb = dash + 1, ce = pe;
            for (at = cb; at < ce; at++)
                if (range[at] == '-') return -1;
            while (ae > ab && pms_fw_ws(range[ae - 1])) ae--;
            while (cb < ce && pms_fw_ws(range[cb])) cb++;
            if (ab == ae && cb == ce) return -1;
            lo = (ab == ae) ? 0 : pms_fw_end(range + ab, ae - ab);
            hi = (cb == ce) ? 9999 : pms_fw_end(range + cb, ce - cb);
        } else {
            lo = hi = pms_fw_end(range + pb, pe - pb);
        }
        if (lo < 0 || hi < 0 || lo > hi) return -1;
        if (lo <= fw && fw <= hi) hit = 1;
        if (e >= n) break;
    }
    return hit;
}

/* major*100+minor -> "14.42" into out (at least 6 bytes); "" for what is no firmware. Returns out. */
static inline char *pms_fw_str(int fw, char *out, size_t outsz) {
    size_t k = 0;
    int major, minor;
    if (!out || !outsz) return out;
    out[0] = 0;
    if (fw < 100 || fw > 9999 || outsz < 6) return out;
    major = fw / 100;
    minor = fw % 100;
    if (major >= 10) out[k++] = (char)('0' + major / 10);
    out[k++] = (char)('0' + major % 10);
    out[k++] = '.';
    out[k++] = (char)('0' + minor / 10);
    out[k++] = (char)('0' + minor % 10);
    out[k] = 0;
    return out;
}

#endif /* PMS_FW_H */
