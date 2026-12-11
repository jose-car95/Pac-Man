# Risk analysis

Probability and impact: Low / Medium / High.

| ID | Risk | Prob. | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | Packaging with PyInstaller for itch.io fails | Low | High | pygame is well supported by PyInstaller (D-009). Early spike in M1: package an empty pygame window and upload it to itch.io. Done on 2026-11-18, it works on Linux: see [packaging-spike.md](packaging-spike.md). The real game was uploaded as a restricted build (#26) and installed from itch.io, with the itch app and as a zip from the browser: it starts and plays (AT-40, 2026-12-11, on a developer's machine). Still to check on the school computers. |
| R-02 | Assigned maze generator misbehaves (tiny sizes, centre inside "42", global `random`) | High (known) | Medium | Adapter + validation + retries (D-004), integration tests against the real package. |
| R-03 | A new version of the generator changes its interface during review | Low | Medium | Single adapter module; tests fail immediately if the interface changes. |
| R-04 | Using a pygame function with no MLX equivalent | Medium | High | Allowed/forbidden table in the README; only `ui/backend/` imports pygame; review checklist; tests that fail if pygame is imported elsewhere or used outside the allowed list (issue #14). |
| R-05 | A traceback reaches the user during the defense | Medium | High | Global `try/except` in the entry point, own exceptions per layer, smoke tests for bad configs. |
| R-06 | Second developer joins late | High | Medium | Flexible split: anyone takes the next Ready issue (team.md). |
| R-07 | One of us cannot explain part of the code (recode) | Medium | High | Every PR reviewed by the other; Claude explains each change; docstrings everywhere. |
| R-08 | Using copyrighted sprites or fonts on a public platform | Low | Medium | Own assets or free-license assets credited in the README. |
