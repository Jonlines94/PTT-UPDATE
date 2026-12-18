# PTT Solutions website

Static, multi-page site for PTT Solutions Limited (independent two-way radio supplier, Burnham-On-Crouch). Black and champagne gold, Apple-style premium design. Includes managed Starlink and VPN yacht connectivity (`services/yacht-connectivity/`).

Staging: https://jonlines94.github.io/PTT-UPDATE/ (noindex)

## Rebuild
```
python3 build.py
SITE_URL=https://www.pttsolutions.co.uk FORM_ENDPOINT=https://formspree.io/f/xxxx python3 build.py   # production
```
Edit copy in `content/site.py`, products in `data/products.json`, styles in `assets/css/site.css`, behaviour in `assets/js/site.js`. Generated pages are committed so GitHub Pages can serve them directly.

See `AUDIT.md` for what was reviewed and its limits, and `OWNER-TODO.md` for items only the business can supply.

## Maintaining products
```
python3 manage.py list
python3 manage.py add                        # guided; rebuilds the site
python3 manage.py set motorola-dm4401e --price 429 --stock out
python3 manage.py image motorola-dm4401e photo.jpg
python3 manage.py remove motorola-dm4401e
```
Entries without a live-shop link are quote-only and show a "Sample listing" badge. Use `set SLUG --live` to remove the badge once a product is real. Reviews go in `data/reviews.json`.
