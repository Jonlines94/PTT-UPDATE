# Still needed from the business

Done since the first checklist: sample products for marine, mobile radios and batteries/chargers; opening hours; repairs and maintenance page; fuller privacy notice; easy product maintenance (`manage.py`); local product-image override. Favicon kept as is.

1. **Go-live.** When everything is approved: `SITE_URL=https://www.pttsolutions.co.uk FORM_ENDPOINT=<form service URL> python3 build.py`. Until then the site stays `noindex` on github.io.
2. **Sample products are not real stock.** The five items marked "Sample listing" (Icom IC-M25 EVO, Motorola DM4401e, PMNN4491, PMNN4543A, PMPN4572A) use real UK market prices (ex VAT, sources in `data/products.json`) but are placeholders for the client demo. Replace with the client's own products and prices, or remove them: `python3 manage.py remove <slug>`.
3. **Missing live-shop products.** Shop pages 4 and 5 (about 18 products) could not be read from the build environment. Send names/links or add them with `python3 manage.py add`.
4. **Product images.** Sample items have no image yet (placeholder shown). Drop `assets/img/products/<slug>.jpg` or run `python3 manage.py image <slug> photo.jpg`. Live-shop photos still load from the live shop until the client supplies their own.
5. **Reviews.** Yell could not be read from here, and browsers cannot read Yell directly. Paste real reviews into `data/reviews.json` as `[{"name":"A. Smith","rating":5,"date":"Mar 2026","text":"..."}]` and rebuild; they appear on the home page with a link to Yell. Only add reviews as published on Yell.
6. **Shipping and returns.** Only the 8.95 pound flat shop rate is confirmed. Send real delivery times, any rates for large, quoted or non-mainland orders, and the returns wording, and the delivery page will be updated.
7. **Opening hours.** 8am to 5pm, seven days; the site says the team works around the clock for urgent requirements. Confirm that wording.
8. **Hire and repairs.** Pages exist with general copy. Add specifics (turnaround, pricing basis, brands repaired) when known.
9. **Privacy notice.** Reviewed and expanded to a UK GDPR style notice. It is a working draft: have the professional company check it, and the retention wording in particular, before go-live.
10. **Marine and mobile ranges.** One marine and one mobile sample only. Add the real range.
