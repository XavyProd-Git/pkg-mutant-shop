# -*- coding: utf-8 -*-
"""What the library renamer WOULD do to a folder - read only, nothing is changed.

    python tools/rename_preview.py <folder> [<folder> ...]

For every .pkg under each folder it prints

    old -> new  (rule)            a rename the renamer plans (companion/server.py plan_pkg_rename)
    old -> new  (rule)  (collision: would become new-2)
                                  the planned name is already taken - by a file that is there, or by
                                  a rename planned before it in the same folder - so the renamer
                                  never overwrites it and uses the next free "-2", "-3" ... instead
    old  (kept: rule 5 ...)       one part of a set - never renamed
    old  (kept: rule 1 ...)       a header that cannot be read - never renamed

and a count at the end, collisions included. The plan is the renamer's own function, and so is the
choice of a free name (server.rename_target), taken in the renamer's own order with its own picture
of the folder as it renames one file after another - so this is exactly its rules 1-5 and its
never-overwrite rule. Whether a planned rename happens NOW is decided by the running app's guards,
which this cannot know: a file served to a console in the last 15 minutes, a title a console is
installing, the first ten minutes of the app's run, a file in use. Those are not renamed by the app
until they clear.

EVERY FILE IS OPENED FOR READING ONLY ('rb'). The script is a tool in the tools folder, so the
companion it imports runs in test mode with the write guard installed - nothing under the real
folders could be written even by mistake.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "companion"))

import pkg_meta                                                       # noqa: E402
import server as S                                                    # noqa: E402


def package_meta(path):
    """What plan_pkg_rename is handed for one file: None when its header cannot be read, else
    parse_pkg's dict ({} when the header reads and its param file does not). Read only."""
    try:
        size = os.path.getsize(path)
        with io.open(path, "rb") as f:
            hdr = pkg_meta.read_header(f, size)
    except (OSError, ValueError):
        hdr = None
    if hdr is None:
        return None
    return pkg_meta.parse_pkg(path) or {}


def preview(folder, out=None):
    """[(relative path, planned name or None, why, final name or None)] for every .pkg under `folder`,
    printed to `out`. The final name is the one the renamer would really give it: the planned name,
    or "<stem>-<n>" when that is taken, or None when no free name is left (it is then not renamed)."""
    w = out or sys.stdout
    rows = []
    for dirpath, dirs, files in os.walk(folder):
        # THE RENAMER'S ORDER (os.walk's own) AND ITS PICTURE OF THE FOLDER: each rename it makes
        # frees the old name and takes the new one before the next file is planned.
        taken = set(os.path.normcase(n) for n in list(files) + list(dirs))

        def exists(p):
            return os.path.normcase(os.path.basename(p)) in taken
        planned = {}
        for fn in files:
            if not fn.lower().endswith(".pkg"):
                continue
            new, why = S.plan_pkg_rename_why(package_meta(os.path.join(dirpath, fn)), fn, files)
            final = None
            if new and new != fn:
                target = S.rename_target(dirpath, new, exists=exists)
                if target:
                    final = os.path.basename(target)
                    taken.discard(os.path.normcase(fn))
                    taken.add(os.path.normcase(final))
            planned[fn] = (new, why, final)
        for fn in sorted(planned, key=lambda x: x.lower()):
            new, why, final = planned[fn]
            rel = os.path.relpath(os.path.join(dirpath, fn), folder)
            if new and new != fn:
                rows.append((rel, new, why, final))
                if final == new:
                    extra = ""
                elif final:
                    extra = "  (collision: would become %s)" % final
                else:
                    extra = "  (collision: no free name - left as it is)"
                w.write("%s -> %s  (%s)%s\n" % (rel, new, why, extra))
            elif why.startswith("rule 1") or why.startswith("rule 5") or why.startswith("rule 3b"):
                rows.append((rel, None, why, None))
                w.write("%s  (kept: %s)\n" % (rel, why))
    return rows


def main(argv):
    if not argv:
        sys.stderr.write(__doc__)
        return 2
    total = kept = collisions = 0
    by_rule = {}
    for folder in argv:
        if not os.path.isdir(folder):
            sys.stdout.write("%s: not a folder\n" % folder)
            continue
        sys.stdout.write("== %s\n" % folder)
        rows = preview(folder)
        for _rel, new, why, final in rows:
            if new:
                total += 1
                rule = why.split(":", 1)[0]
                by_rule[rule] = by_rule.get(rule, 0) + 1
                if final != new:
                    collisions += 1
            else:
                kept += 1
    sys.stdout.write("%d rename(s) planned%s, %d collision(s), %d file(s) kept as they are\n"
                     % (total, (" (" + ", ".join("%s: %d" % (k, by_rule[k]) for k in sorted(by_rule))
                                + ")") if by_rule else "", collisions, kept))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
