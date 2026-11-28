# Browser tests

Checks for the shell's controls and UX (the 2026 design pack work) that drive the real site in headless Chrome. They are
for development only: nothing here is part of the site, and `deploy.sh` leaves this folder out.

## Running

You need Python 3, Playwright for Python and Google Chrome:

```
pip install playwright
python tests/run_all.py            # every test (about 15 minutes)
python tests/run_all.py keys phone # just these (file names without test_ and .py)
python tests/test_keys.py          # one test on its own (needs the site served, below)
```

`run_all.py` starts `tests/serve.py` (the repository folder at http://localhost:8771/) when nothing answers there. Each
test prints PASS / FAIL lines and a total, and exits non-zero on any failure. Pictures go to `tests/out/` (not committed).

Settings (environment variables):
- `MX_URL`: the site to test (default `http://localhost:8771/`); for the test copy, `https://mathexplorer.thedigitalspace.net/mobile/`.
- `MX_BROWSER`: `chrome` (default), `msedge`, or `chromium` for Playwright's own (`playwright install chromium`).
- `MX_HEADED=1`: show the browser.
- `MX_WIDTHS`: phone widths for `test_phone.py` (default `320,360,390,412`).

Automated browsers skip the first-visit card and tour unless the address has `?tourTest` (or `?analyticsTest`, which also
shows the consent bar locally); the tests add it where they need it. A cold first load can take over 12 s while the first
shader compiles, so waits are generous.

## What each test covers

| Test | Checks |
|---|---|
| `test_keys.py` | Keyboard (U01–U03, U08, U16): focused controls keep Space, Enter and arrows; Space on the page pauses or starts the main motion; toolbar buttons work while a control has focus; menu and dialog keys; tour keys |
| `test_touch.py` | Touch (U05, U06, U13): full-screen Exit on touch, long press resets with Undo, reset then Undo in each explorer, Calm motion |
| `test_history.py` | Undo / Redo (U14): steps from the wheel, drags and panel controls, buttons and Ctrl+Z / Ctrl+Shift+Z / Ctrl+Y, redo cleared by a new change, reset bar, pasted links, phone More row |
| `test_history_3d.py` | Undo restores the 3D explorers' view exactly; Polytopes and Knots pause on Undo |
| `test_audit.py` | Screen readers (U04): every control in all 12 panels named, chosen buttons stated, slider values, no duplicate ids (`-v` lists problems; uses `audit.js`) |
| `test_names.py` | The same through shape and mode changes, and states and values following clicks and sliders |
| `test_onboard.py` | First visit (U09) and fewer settings (U17): welcome card, Not now, Take the tour, shared links, each explorer's suggestion, the short panel, returning visitors |
| `test_phone.py` | Phones: player and More row on one line from 320 px, nothing past the screen edge, legend clear, "Tap the picture", tour highlights on screen |
| `test_wave_leave.py` | Leaving Waves while a plate is still being solved throws nothing |

Known: motion keeps going in some explorers between reading the address and acting, so checks pause first where an exact
address matters.
