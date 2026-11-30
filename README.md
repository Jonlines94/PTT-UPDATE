# PTT Solutions website

Static, multi-page site for PTT Solutions Limited (independent two-way radio supplier, Burnham-On-Crouch). Navy / charcoal / electric blue design.

Staging: https://jonlines94.github.io/PTT-UPDATE/ (noindex)

## Rebuild
```
python3 build.py
SITE_URL=https://www.pttsolutions.co.uk FORM_ENDPOINT=https://formspree.io/f/xxxx python3 build.py   # production
```
Edit copy in `content/site.py`, products in `data/products.json`, styles in `assets/css/site.css`, behaviour in `assets/js/site.js`. Generated pages are committed so GitHub Pages can serve them directly.

See `AUDIT.md` for what was reviewed and its limits, and `OWNER-TODO.md` for items only the business can supply.
