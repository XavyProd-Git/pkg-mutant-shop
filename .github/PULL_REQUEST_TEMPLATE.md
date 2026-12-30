## What this changes

<!-- One paragraph. What behaviour is different afterwards? -->

## Why

<!-- What went wrong, or what was missing. If a console told you something, quote it. -->

## How it was checked

<!-- Delete what does not apply. "It should work" is not a line in this list. -->

- [ ] `python tools/ready_check.py` is green
- [ ] Exercised on hardware: PS5 / PS4 / neither
- [ ] A test pins the new behaviour, and was **perturbed to red** to prove it can fail
- [ ] A new `tools/test_*.py` or `tools/check_*.py` is in `ready_check.py`'s list, marked `# LIVE` on its
      first line, or named in its `NOT_OFFLINE` with the reason
- [ ] Every user-facing string is in all twenty-five languages (`python tools/i18n_report.py --check`)
- [ ] If a console-side route that changes anything was added, it is a marked POST in
      `route_changes_state()` of every console that serves it
- [ ] If a payload the PS5 build carries changed, its pin in `tools/sync_payload_bins.py` changed with it
- [ ] If an artifact changed, the right build was run
      (`build_exe.cmd`, `ps5-app/onconsole/build-wsl.sh`, **`ps4-app/build-all-wsl.sh`** — the whole
      chain, or the PS4 ELF can carry an old in-game helper or home-screen package)

## Anything that is now true but not obvious

<!-- The thing the next person would otherwise have to rediscover. -->
