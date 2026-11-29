# PROXIMETRIC
Human proximity as a parameter for spatial design — research prototype 02.

## Run
- Open `index.html` in a recent browser with internet access. The self-contained HTML loads Pyodide 0.29.3 from jsDelivr and executes the embedded Python model. No account is needed to run the application. The runtime is a third-party dependency.
- Offline alternative: install Python 3 on your computer, unzip the package, open a terminal in the extracted directory, run `python server.py` (or `py server.py` on Windows), and open `http://127.0.0.1:8765/?local=1` in a browser. Stop the server with Ctrl+C. No pip packages needed.
- Command-line model: `python model.py 2 4 6 3 --aspect 1.5`.
- Tests: `python -m unittest -v`.
- If you change `model.py` or `index.template`, run `python build.py` to rebuild the standalone HTML.

## Publish
Create a GitHub repository with an eligible account, upload `index.html` at its root (the other files are optional for source transparency), then Settings → Pages → Deploy from a branch → main → / (root) → Save. Use the published URL displayed by GitHub; verify from a second browser before creating a static QR code. For an existing deployment, overwrite the files in the same repository and branch; its URL and QR code remain unchanged.
Official guide: https://docs.github.com/en/pages/quickstart

## Model
Four integer counts specify people relative to one additional reference at (0,0). Zones in metres: [0,.45), [.45,1.20), [1.20,3.70), [3.70,infinity). The search samples the public ring to 6.20 m; it is not a theoretical upper bound. All pairs are separated by at least .40 m (modelled disks of diameter .40 m), centres are at least .25 m from walls, and the rectangle is expanded to match a user-defined exact longer-side/shorter-side ratio from 1 to 5 (default 2.5). These are chosen computational assumptions, not ergonomic recommendations or findings from Hall. The intimate count is capped at six, because seven points around the reference within radius .45 m cannot maintain the assumed separation. Outer counts are capped at 12 for this prototype. Zero counts are valid (one reference occupant).

The search starts with a feasible circular baseline, tests rotated ring arrangements and greedy placements on sampled polar grids, then checks sampled rotations and hull-edge orientations. It reports the smallest feasible padded rectangle found, not a guaranteed global minimum. The baseline is an illustrative evenly spaced radial arrangement, not a conventional architectural standard. The app does not measure mutual social relationships beyond distances to the reference and a uniform separation constraint. It does not account for furniture, movement, walls with openings, accessibility, building codes, or human comfort. Do not use as a minimum building area or design certification.

## Verification
See tests.txt for this revision’s Python tests. The updated public deployment and browser runtime must be checked after replacing the files.

## References
Hall, E. T. (1966). The Hidden Dimension. Doubleday.
Sorokowska et al. (2017). Preferred interpersonal distances: A global comparison. https://doi.org/10.1177/0022022117698039
Pyodide quickstart: https://pyodide.org/en/0.29.3/usage/quickstart.html

AI assistance was used in the development of this prototype. Review the code and disclose assistance according to the requirements of the receiving institution.
