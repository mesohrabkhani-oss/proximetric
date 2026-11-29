# PROXIMETRIC / 03 — Pairwise spatial design

Research prototype inspired by Edward T. Hall's proxemics. This version replaces the reference-person model entirely. It accepts 2–16 people, a symmetric pairwise zone matrix and an exact longer-side/shorter-side ratio from 1 to 5. There is no reference person and no additional person is added. Initial six-person preset: three pairs, personal distances within each pair, social distances across pairs. All default assignments are editable, not inferred social preferences.

## Publish (existing GitHub Pages site)
Upload all eight files from this ZIP to the root of the existing `main` branch, replacing the older files. Commit, then confirm the newest Pages deployment is successful. Refresh the site with Ctrl+F5. The URL and existing QR code remain unchanged. `index.html` contains the Python source and loads Pyodide 0.29.3 from jsDelivr in a browser worker. Internet access is required for the runtime; no backend is needed. The browser/CDN path must be tested on the deployed website; it was not independently executed here.

## Local use
Python 3.10+; standard library only. Run `python server.py`, open `http://127.0.0.1:8765/?local=1`. Run `python -m unittest -v` for the tests. If you edit the Python or template, run `python build.py` to regenerate `index.html`. `index.html` is the only file needed by the deployed app at runtime (plus the external Pyodide runtime); other files document/reproduce it.

## Model
For n people the matrix contains n(n−1)/2 unique pairs. Each pair has one distance interval (metres): intimate [0.40, 0.45), personal [0.45, 1.20), social [1.20, 3.70), public [3.70, infinity). The theoretical intimate range starts at zero; the model intersects it with the assumed non-overlap constraint (0.40 m centre spacing). A 0.25 m centre-to-wall clearance and rectangular envelope are fixed assumptions. They are not building standards or measured comfort values. The algorithm uses a 0.0002 m interior search buffer and a 1e-7 m lower-bound validation tolerance. It checks triangle contradictions, runs seeded multi-start alternating pairwise distance projections, tests rotations, and tries progressively smaller exact-ratio boxes. The returned rectangle has its long side horizontal. Returned coordinates, pair distances, and bounds are available in JSON. A found layout is checked against every pair and the envelope. A search failure is not proof of impossibility; a triangle contradiction is a sufficient certificate of infeasibility. A best-found area is not a global optimum or a legal/usable room area. Furniture, circulation, accessibility, building regulations and behavioural validation are out of scope. All pairs are symmetric by design; real individual preferences may be asymmetric.

## Interface
Select a zone colour and click an editable upper-triangle cell, or apply it to all pairs. The lower triangle mirrors the upper triangle. The paired-groups preset is only a quick way to populate the same advanced matrix. A row in the output verification table highlights that pair; links can be hidden. When the inputs change, the previous result is cleared. JSON contains exact unrounded coordinates and dimensions; visual dimension labels are rounded.

## Tests
`tests.txt` records seven automated Python test groups, including independently recomputed distances, box margins, ratio, reproducibility, invalid inputs, proven triangle contradiction and unsuccessful search. The browser UI was exercised using a test bridge to the actual CPython model (ratio change, contradiction, recovery, JSON export, mobile viewport); direct browser navigation was blocked in this environment, so the deployed Pyodide worker remains to be verified. No user study or building-code compliance testing has been performed. Code and UI developed with AI assistance; disclose and review as appropriate.

## References
- Hall, E. T. (1966). *The Hidden Dimension*. Doubleday.
- Sorokowska et al. (2017). Preferred interpersonal distances: A global comparison. *Journal of Cross-Cultural Psychology*. https://doi.org/10.1177/0022022117698039
