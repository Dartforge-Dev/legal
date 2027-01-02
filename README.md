# DartForge web pages

Published by GitHub Pages from `main` at https://dartforge-dev.github.io/legal/

- `index.html`, `scorer/`, `checkout-chart/`, `games/` and one folder per game are written by `python3 site-src/build.py`. Edit that file, not the pages.
- `scorer/engine.js`, `scorer/page.js` and `r/result.js` are written by hand.
- `r/` shows a result shared from the app or the scorer. The result is in the address after the `#`, so it never reaches a server. The app links here (`ResultSharing.RESULT_PAGE`): keep the address working.
- `privacy-policy.html`, `delete-account.html`, `giving.html`, `open-beta-terms.html` and `get/` are separate and not touched by the build.
