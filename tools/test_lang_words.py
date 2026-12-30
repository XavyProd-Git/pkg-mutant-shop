#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PERTURBED: ko phb_homebrews back to the misspelt word -> "ko: no broken or foreign word"
# PERTURBED: pt sec_games back to the Brazilian label -> "pt: no broken or foreign word"
# PERTURBED: vi gp_mod_master_undo without its accents -> "vi: the master-code notes are written with the language's own letters"
# PERTURBED: ar msg_err_source_file_not_found names the button by another form -> "ar: msg_err_source_file_not_found names set_btn_rescan_library as the button does"
# PERTURBED: (4.0.4) de msg_err_file_not_found_on_console names the library's old header Rescan again -> "de: msg_err_file_not_found_on_console names set_btn_rescan_library as the button does"
# PERTURBED: (4.0.4) the English msg_err_source_file_not_found without the Settings section -> "en: msg_err_source_file_not_found names sec_games as the button does"
# PERTURBED: fr msg_err_no_local_cheat_found names the section by its old title -> "fr: msg_err_no_local_cheat_found names sec_cheats as the button does"
# PERTURBED: de tm_clean_reinstall_of_1_on_your_console back to the English menu path -> "de: one wording of the console's Options > Delete path"
# PERTURBED: th gp_dest_default_tip_ps4 without OPTIONS -> "every language: the PS4 install-location tip names OPTIONS"
# PERTURBED: ru msg_delete_confirm_a opens with another language's quote -> "ru: the split confirmations open and close with the language's quotes"
# PERTURBED: zh ui_tip_verify with ASCII commas -> "zh: no ASCII comma between two Chinese characters"
# PERTURBED: pt tm_freed back to "liberados" -> "pt: no broken or foreign word"
# PERTURBED: de msg_err_no_local_cheat_found names the library's Rescan again -> "de: msg_err_no_local_cheat_found names set_btn_sort_cheats as the button does"
# PERTURBED: the English msg_err_no_local_cheat_found names Rescan again -> "en: msg_err_no_local_cheat_found names set_btn_sort_cheats as the button does"
# PERTURBED: the English q_next_restart names Restart again -> "en: q_next_restart names phb_run as the button does"
# PERTURBED: a second, older gp_dest_default_tip_ps4 below the first in the page -> "every language: the PS4 install-location tip names OPTIONS" (en)
# PERTURBED: control - the page and the 24 files unchanged -> green
"""THE WORDS OF THE 25 LANGUAGES (web/lang/*.js and the English in web/index.html).   Run: python tools/test_lang_words.py

i18n_report.py proves every language HAS every string; nothing there reads one. A proofreading pass
found the same few faults in many files, and each of them is one a program can see:

  * a word that does not exist (a typing slip inside a script), or a word of the neighbouring variant
    of the language in a file written in the other one;
  * a sentence typed without the language's own letters (maitre, codigo, glownego);
  * a message that tells the reader to press a button by a name no button has;
  * the console's own menu path (Options > Delete) in English in one message and translated in the
    three messages beside it;
  * a quotation opened with one language's mark and closed with another's, in a sentence that is cut
    in two around the game's name;
  * ASCII commas inside Chinese text.

The English is read with the others wherever a check is not about one language: a message that names
a button nothing is called was wrong in English first, and 24 translations followed it. It is read as
the browser reads it - a key written twice keeps its last value.

A key still listed in tools/fixtures/i18n_pending.txt is not read: its file carries a translation of
the older English until the new one is in. With that file gone every string is.

--lang-dir DIR and --page FILE read the files of another folder and another page.
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG_DIR = os.path.join(ROOT, "web", "lang")
PENDING = os.path.join(ROOT, "tools", "fixtures", "i18n_pending.txt")
PAGE = os.path.join(ROOT, "web", "index.html")
PAIR = re.compile(r'(?<![\w$.])([A-Za-z_]\w*)\s*:\s*"((?:[^"\\\n]|\\.)*)"')
ENTRY = re.compile(r'(?m)^  ([A-Za-z_]\w*):"((?:[^"\\\n]|\\.)*)"(?:,|\};)$')

# Fragments that are not words of the language (or belong to its other variant). Each was in the file.
BROKEN = {
    "ar": ("حدأ", "واوصل"),
    "de": ("schliesse", "loeschen", "Prüfen Sie"),
    "es": ("codigo",),
    "fr": ("maitre", "Desactiver", "desactivez", "Lance le", "ajoutes-en", "rouvre-le", "appuie sur"),
    "hi": ("जवाफ", "दोहराँयें", "कुल ", " अम ", "हटाएं"),
    "ja": ("この ゲーム",),
    "ko": ("홈브류", "움답", "내림받", "본제에", "보열기", "서버스", "아니오"),
    "nl": ("Uitvoeren",),
    "pl": ("Nie zainstalowan", ", nie zainstalowan", "glownego", "wlacz", "wylacz"),
    "pt": ("Seus ", "seus ", "O seu ", "CONFIGURAÇÕES", "Salvar", "Conexão", "Reescanear", "onsoles",
           "rapaça", "trapaca", "arquivo de cheat", "arquivos de cheat", "Exibindo", "rodando", "deu errado", "codigo", "erifique", "liberad", "os menores", "Console"),
    "tr": ("Kütüphane", "ihtiyac ", "kendiliginden", "kapattiginda"),
}

# Languages whose two master-code notes cannot be written with ASCII letters alone.
OWN_LETTERS = ("cs", "es", "fr", "hu", "pl", "pt", "ro", "sv", "tr", "vi")

# message -> the label of the control (or section) it names
NAMES = (
    ("phb_ours_downloaded", "phb_run"),
    # what is left to do, on a tile and in the Queue: a tile has Run and Send again, and no third button
    ("phb_pending_restart", "phb_run"),
    ("phb_pending_game", "phb_run"),
    ("phb_pending_transfer", "phb_run"),
    ("phb_run_unknown", "phb_run"),
    ("phb_game_requires", "phb_run"),
    ("q_next_restart", "phb_run"),
    ("q_next_after_game", "phb_run"),
    ("q_next_after_transfer", "phb_run"),
    ("q_next_send_again", "phb_reinstall"),
    ("q_next_console_off", "phb_update"),
    ("gp_dest_console_only_tip", "msg_menu_move_to_drive"),
    ("msg_drive_console_only_tip", "msg_menu_move_to_drive"),
    ("tm_already_has_a_copy_on_this_ps5", "msg_menu_move_to_drive"),
    ("msg_confirm_second_copy_c", "msg_menu_move_to_drive"),
    ("ui_cheats_drop_mid", "set_btn_sort_cheats"),
    # the one button of Settings > Cheats & mods
    ("msg_err_no_local_cheat_found", "set_btn_sort_cheats"),
    ("msg_err_no_local_cheat_found", "sec_cheats"),
    # (4.0.4) the button these two name is Settings' own, Rescan the library in Settings > Your games: the header's
    # Rescan went, and gp_lib_empty_no_pkgs - which named it too and was never shown - went with it
    ("msg_err_source_file_not_found", "set_btn_rescan_library"),
    ("msg_err_source_file_not_found", "sec_games"),
    ("msg_err_file_not_found_on_console", "set_btn_rescan_library"),
    ("msg_err_file_not_found_on_console", "sec_games"),
    ("msg_dev_no_peers", "ui_btn_find_pcs"),
    ("msg_q_empty_pick_a_game", "msg_btn_install"),
    # Settings > Your games
    ("tm_there_is_no_games_folder_set_yet", "sec_games"),
    ("gp_lib_empty_any", "sec_games"),
    ("gp_lib_empty_ps4", "sec_games"),
)

MENU_PATH = ("tm_clean_reinstall_of_1_on_your_console", "tm_clean_reinstall_of_1_on_your_ps5",
             "gp_delete_from_home", "msg_clean_confirm_package_body")
PATH_RE = re.compile(u"[(（]([^()（）\n]+?)\\s*([←→])\\s*([^()（）\n]+?)[)）]")

# the sentence is shown as  a + name + b
SPLIT = (("msg_clean_confirm_backup", "msg_clean_confirm_backup_body"),
         ("msg_clean_confirm_backup", "msg_clean_confirm_package_body"),
         ("msg_delete_confirm_a", "msg_delete_confirm_b"))
QUOTES = {"cs": "„“", "de": "„“", "hu": "„”", "pl": "„”", "ro": "„”", "ru": "«»", "uk": "«»",
          "sv": "””", "fr": "«»"}

CHECKS = [0]
FAILS = []


def ok(cond, label, detail=""):
    CHECKS[0] += 1
    if not cond:
        FAILS.append(label)
    print("  %s  %s%s" % ("ok  " if cond else "FAIL", label, "" if cond or not detail else "  -> " + detail))


def pending():
    if not os.path.exists(PENDING):
        return set()
    with io.open(PENDING, encoding="utf-8") as f:
        return set(ln.split("#")[0].strip() for ln in f) - {""}


def load(folder):
    out, skip = {}, pending()
    for name in sorted(os.listdir(folder)):
        if name.endswith(".js"):
            with io.open(os.path.join(folder, name), encoding="utf-8") as f:
                text = f.read()
            out[name[:-3]] = dict((k, json.loads('"' + v + '"')) for k, v in ENTRY.findall(text)
                                  if k not in skip)
    return out


def english(page):
    """{key: value} of the page's own dictionary. dict() keeps the last of two, as the browser does."""
    with io.open(page, encoding="utf-8") as f:
        text = f.read()
    i = text.index("en:{", text.index("var I18N="))
    m = re.search(r'\{(?:[^"{}]|"(?:[^"\\\n]|\\.)*")*\}', text[i:])
    return dict((k, json.loads('"' + v + '"')) for k, v in PAIR.findall(m.group(0)))


def label_of(value):
    """The words of a control: without the picture in front of it and the dots after it."""
    return re.sub(r"^\W+", "", value.replace("…", "")).strip()


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    folder = argv[argv.index("--lang-dir") + 1] if "--lang-dir" in argv else LANG_DIR
    page = argv[argv.index("--page") + 1] if "--page" in argv else PAGE
    langs = load(folder)
    en = english(page)
    ok(len(langs) == 24 and len(set(len(d) for d in langs.values())) == 1 and min(len(d) for d in langs.values()) > 800,
       "24 language files read, each with the same number of strings", str(dict((c, len(d)) for c, d in langs.items())))

    ok(len(en) > 800 and all(k in en for pair in NAMES for k in pair), "the English dictionary is read from the page",
       "%d strings" % len(en))

    for code, words in sorted(BROKEN.items()):
        hit = ["%s in %s" % (w.strip(), k) for k, v in langs[code].items() for w in words if w in v + " "]
        ok(not hit, "%s: no broken or foreign word" % code, "; ".join(hit[:6]))

    for code in OWN_LETTERS:
        bare = [k for k in ("gp_mod_master_keep", "gp_mod_master_undo")
                if not any(ord(ch) > 127 and ch.isalpha() for ch in langs[code][k])]
        ok(not bare, "%s: the master-code notes are written with the language's own letters" % code, ", ".join(bare))

    every = dict(langs, en=en)
    for code, d in sorted(every.items()):
        for msg, lab in NAMES:
            if msg not in d:        # still waiting for its translation
                continue
            want = label_of(d[lab])
            ok(want and want.lower() in d[msg].lower(),
               "%s: %s names %s as the button does" % (code, msg, lab), "no “%s” in: %s" % (want, d[msg][:90]))

    for code, d in sorted(every.items()):
        seen = {}
        for k in MENU_PATH:
            m = PATH_RE.search(d[k])
            seen.setdefault(m.groups() if m else None, []).append(k)
        ok(len(seen) == 1 and None not in seen, "%s: one wording of the console's Options > Delete path" % code,
           "; ".join("%s: %s" % (" ".join(p) if p else "none", ", ".join(ks)) for p, ks in seen.items()))

    missing = [c for c, d in sorted(every.items()) if "OPTIONS" not in d["gp_dest_default_tip_ps4"]]
    ok(not missing, "every language: the PS4 install-location tip names OPTIONS", ", ".join(missing))

    for code, pair in sorted(QUOTES.items()):
        bad = []
        for a, b in SPLIT:
            opened, closed = langs[code][a].rstrip()[-1:], langs[code][b].lstrip()[:1]
            if opened + closed != pair:
                bad.append("%s … %s: %s%s" % (a, b, opened, closed))
        ok(not bad, "%s: the split confirmations open and close with the language's quotes" % code, "; ".join(bad))

    for code in ("zh", "zh-Hant"):
        hit = [k for k, v in langs[code].items() if re.search(u"[一-鿿],|,[一-鿿]", v)]
        ok(not hit, "%s: no ASCII comma between two Chinese characters" % code, ", ".join(hit[:8]))

    print()
    print("test_lang_words: %s (%d checks%s)" % ("OK" if not FAILS else "FAILED", CHECKS[0],
                                                 (", %d failed" % len(FAILS)) if FAILS else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
