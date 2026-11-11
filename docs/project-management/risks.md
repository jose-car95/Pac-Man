# Risk analysis

Probability and impact: Low / Medium / High.

| ID | Risk | Prob. | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | Packaging MLX (native `.so`, X11) with PyInstaller for itch.io fails | Medium | High | Early spike in M1: package an empty MLX window and upload it to itch.io. `Renderer` port allows switching library if needed (D-001). |
| R-02 | Assigned maze generator misbehaves (tiny sizes, centre inside "42", global `random`) | High (known) | Medium | Adapter + validation + retries (D-004), integration tests against the real package. |
| R-03 | A new version of the generator changes its interface during review | Low | Medium | Single adapter module; tests fail immediately if the interface changes. |
| R-04 | Using a graphics function with no MLX equivalent | Low | High | MLX chosen (D-001); only `ui/backend/` touches the library. |
| R-05 | A traceback reaches the user during the defense | Medium | High | Global `try/except` in the entry point, own exceptions per layer, smoke tests for bad configs. |
| R-06 | Second developer joins late | High | Medium | Flexible split: anyone takes the next Ready issue (team.md). |
| R-07 | One of us cannot explain part of the code (recode) | Medium | High | Every PR reviewed by the other; Claude explains each change; docstrings everywhere. |
| R-08 | Using copyrighted sprites or fonts on a public platform | Low | Medium | Own assets or free-license assets credited in the README. |
