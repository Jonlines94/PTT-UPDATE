#!/usr/bin/env python3
"""Easy product maintenance for the PTT site.

  python3 manage.py list
  python3 manage.py add            # asks questions, then rebuilds the site
  python3 manage.py remove SLUG
  python3 manage.py set SLUG --price 99.5 --stock out|in --name "New name" --image URL
  python3 manage.py image SLUG path/to/photo.jpg   # copies the photo in and rebuilds
  python3 manage.py build

Products live in data/products.json (one entry each). You can also edit that file by hand.
Prices are ex VAT. Add --no-build to skip the automatic rebuild.
"""
import argparse, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "products.json")
CATS = ["handheld-radios", "digital-radios", "analogue-radios", "licence-free-radios", "licensed-radios",
        "marine-radios", "mobile-radios", "repeaters", "earpieces-headsets", "batteries-chargers", "accessories"]

def load(): return json.load(open(DATA, encoding="utf-8"))
def save(d): json.dump(d, open(DATA, "w", encoding="utf-8"), indent=1, ensure_ascii=False); open(DATA, "a").write("\n")
def rebuild(args):
    if not getattr(args, "no_build", False):
        subprocess.run([sys.executable, os.path.join(ROOT, "build.py")], check=True)
def slugify(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def find(d, slug):
    for p in d:
        if p["slug"] == slug: return p
    sys.exit(f"No product with slug '{slug}'. Run: python3 manage.py list")
def ask(q, default=""):
    v = input(f"{q}{' [' + default + ']' if default else ''}: ").strip()
    return v or default

def cmd_list(a):
    for p in load():
        print(f"{p['slug']:42} {p['brand']:10} {p['price']:>8}  {'in ' if p['in_stock'] else 'OUT'}  {'SAMPLE' if p.get('demo') else ''}")

def cmd_add(a):
    d = load()
    name = a.name or ask("Product name (e.g. Motorola DP4401e)")
    slug = slugify(name)
    if any(p["slug"] == slug for p in d): sys.exit(f"'{slug}' already exists.")
    print("Categories:", ", ".join(CATS))
    cats = [c.strip() for c in (a.cats or ask("Categories (comma separated)")).split(",") if c.strip()]
    bad = [c for c in cats if c not in CATS]
    if bad: sys.exit(f"Unknown categories: {bad}")
    price = float(a.price or ask("Price ex VAT in pounds (e.g. 307)"))
    p = dict(slug=slug, name=name, model=a.model or ask("Model", name.split(" ", 1)[-1]), brand=a.brand or ask("Brand", name.split(" ")[0]),
             categories=cats, price=price, from_price=a.from_price, in_stock=a.stock != "out",
             url=a.url if a.url is not None else ask("Link to buy it on the live shop (blank = quote only)"), image=a.image if a.image is not None else ask("Image URL (blank = placeholder)"),
             blurb=a.blurb or ask("One-line description"), tag=a.tag or "", features=[], specs=[])
    if not a.blurb and not a.cats:
        print("Features, one per line (blank line to finish):")
        while (f := input("  - ").strip()): p["features"].append(f)
        print("Specs as Label: Value, one per line (blank line to finish):")
        while (f := input("  - ").strip()):
            if ":" in f: k, v = f.split(":", 1); p["specs"].append([k.strip(), v.strip()])
    if not p["url"]: p["demo"] = True
    d.append(p); save(d); print(f"Added {slug}"); rebuild(a)

def cmd_remove(a):
    d = load(); find(d, a.slug); d = [p for p in d if p["slug"] != a.slug]; save(d); print(f"Removed {a.slug}"); rebuild(a)

def cmd_set(a):
    d = load(); p = find(d, a.slug)
    if a.price is not None: p["price"] = a.price
    if a.stock: p["in_stock"] = a.stock == "in"
    if a.name: p["name"] = a.name
    if a.image: p["image"] = a.image
    if a.live: p["demo"] = False
    save(d); print(f"Updated {a.slug}"); rebuild(a)

def cmd_image(a):
    d = load(); find(d, a.slug)
    ext = os.path.splitext(a.path)[1].lower() or ".jpg"
    dest = os.path.join(ROOT, "assets", "img", "products", a.slug + ext)
    shutil.copy(a.path, dest); print(f"Copied to {dest}"); rebuild(a)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-build", action="store_true")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("list").set_defaults(f=cmd_list)
    s = sp.add_parser("add"); s.set_defaults(f=cmd_add)
    for k in ("name", "cats", "model", "brand", "url", "image", "blurb", "tag"): s.add_argument("--" + k)
    s.add_argument("--price", type=float); s.add_argument("--stock", choices=["in", "out"]); s.add_argument("--from-price", action="store_true")
    s = sp.add_parser("remove"); s.add_argument("slug"); s.set_defaults(f=cmd_remove)
    s = sp.add_parser("set"); s.add_argument("slug"); s.add_argument("--price", type=float); s.add_argument("--stock", choices=["in", "out"])
    s.add_argument("--name"); s.add_argument("--image"); s.add_argument("--live", action="store_true", help="remove the Sample badge"); s.set_defaults(f=cmd_set)
    s = sp.add_parser("image"); s.add_argument("slug"); s.add_argument("path"); s.set_defaults(f=cmd_image)
    sp.add_parser("build").set_defaults(f=lambda a: rebuild(a))
    a = ap.parse_args(); a.f(a)

if __name__ == "__main__":
    main()
