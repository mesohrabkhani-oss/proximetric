# PROXIMETRIC 03 — server-side edition

Same pairwise model and interface as V03. The browser sends numerical inputs to POST /api/solve; the Python model is executed on the server, not shipped to clients. The WSGI app serves only /, /index.html, /health, and POST /api/solve. There is no static directory listing or Python-source endpoint. Browser HTML/CSS/JS, numerical inputs/outputs and published research assumptions are necessarily visible.

## Local preview (Python 3.10+)
Extract the ZIP, open a terminal inside the folder, run `python app.py`, then open http://127.0.0.1:8765/ . This local preview is not a production server. Run `python -m unittest -v` to reproduce the 13 tests.

## Hosting
Do not upload this package to a public GitHub repository or GitHub Pages. Use a private repository or private upload to an eligible Python hosting provider. A school/university-managed server is another option. Follow the provider's age and account eligibility requirements. The WSGI entry point is `app:application`. For a production environment use a maintained WSGI server (e.g. Gunicorn), HTTPS, request limits, timeouts and resource/rate limits at the hosting layer. Example Gunicorn start command on Linux: `gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 60 app:application` (install a current compatible Gunicorn release on the host). This ZIP does not deploy a hosted service. Public endpoint requests may consume compute; production infrastructure and rate limiting need separate verification. The interface and API should be hosted on the same origin. Do not configure a public static-file root over the project directory. Do not enable debug mode or expose the Git history. Test /model.py and /app.py on the final site; both should return 404. Test normal calculations and JSON export before publishing a QR code.

## Existing GitHub Pages URL
The old public repository contains the Python source and its historical versions. Back up the project and make the old repository private (this may disable Pages). Removing current files does not remove Git history. Previously downloaded, forked, or cached copies may remain accessible. To keep the same QR destination, after the private app has been deployed, rename the old private repository and create a new public `proximetric` repository with only a redirect page to the new app URL; then enable Pages on that clean repository and test the old URL. Alternatively generate a new QR directly to the new app. Never put private source files in the new public repository.

## Research model
Unchanged from V03: 2–16 people; symmetric pairwise zone intervals; exact aspect ratio 1–5; 0.40 m body diameter, 0.25 m centre-to-edge margin. Heuristic best-found geometric envelope, not a global optimum or building standard. No furniture, circulation, accessibility, or behavioural validation. AI-assisted code and graphics; review and disclose appropriately.

## Theory section update
The two bottom panels have been replaced by a single theoretical foundation panel. The calculation engine and client-side application logic are unchanged. The output remains labelled geometric only; numerical assumptions and technical details remain in this private documentation.
