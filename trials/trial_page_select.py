"""Deneme 13: düzeltilmiş sayfa seçimi (v2), eski kuralla aynı ana sayfalarda yan yana.

Kullanım: trial_page_select.py fetch  -> ana sayfaları okur, iki kuralın seçimlerini kaydeder, birleşimini kural adı olmadan basar
          trial_page_select.py score  -> trial_page_select_labels.json etiketleriyle sayar
Kriter (denemeden önce yazıldı):
- Seçilen ilk ürün sayfası, ayrı ürün sayfası olan sitelerin en az %85'inde gerçekten ürün/hizmet sayfası ve v1'den düşük değil.
- Aynı sayfanın iki kez seçildiği site 0.
- Kariyer ya da hakkımızda diye yanlış sayfa seçilen site en fazla 1.
"""
import json
import random
import sys

from playwright.sync_api import sync_playwright

from sitefind import OUT, ca_bundle, host, load_companies
from sitescan import BROWSER_THRESHOLD, _page_key, get, parse, read_home, render, select_pages, select_pages_v2
from trial_prompt_v3 import TRIAL9
from trial_prompt_v3 import sample as trial12_sample
from trial_site_scan import SEEN

PICKS_FILE = OUT / "trial_page_select.json"


def fetch() -> None:
    bundle = ca_bundle()
    used = SEEN | TRIAL9 | {host(c[1]) for c in trial12_sample()}
    pool = [c for c in load_companies() if c[1] and host(c[1]) and host(c[1]) not in used]
    random.seed(20261126)
    sample = random.sample(pool, 15)
    print(f"havuz: {len(pool)}")
    records = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for name, url, _sector in sample:
            final, html, note = read_home(url, bundle)
            use_browser = len(parse(html)[0].split()) < BROWSER_THRESHOLD
            if use_browser:
                final, html = render(browser, final or url)
            text, links = parse(html)
            picks = {"v1": select_pages(final, links), "v2": select_pages_v2(final, links)} if final else {"v1": {}, "v2": {}}
            records[host(url)] = {"base": final, "words": len(text.split()), "browser": use_browser, "note": note,
                                  "picks": {v: {c: [i[0] for i in items] for c, items in d.items()} for v, d in picks.items()}}
            menu, seen = [], set()
            for href, t in links:
                t = t[:28]
                if t and len(t.split()) <= 4 and t not in seen:
                    seen.add(t)
                    menu.append(f"{t}{'(#)' if '#' in href else ''}")
            print(f"\n=== {host(url)} [{name[:40]}] kelime={len(text.split())} tarayıcı={use_browser} {note}")
            print("  menü:", " | ".join(menu[:32])[:620])
            union = {}
            for d in picks.values():
                for c, items in d.items():
                    for u, t, _ in items:
                        union.setdefault((c, _page_key(u)), (u, t))
            for (c, key), (u, t) in sorted(union.items()):
                page = render(browser, u)[1] if use_browser else get(u, bundle)[1]
                body = parse(page)[0].split()
                print(f"  {c:8} [{t[:28]}] {key[-60:]} kelime={len(body)} | {' '.join(body[:6])[:60]} … {' '.join(body[len(body)//2:len(body)//2+14])[:110]}")
        browser.close()
    PICKS_FILE.write_text(json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8")


def score() -> None:
    records = json.loads(PICKS_FILE.read_text())
    from trial_page_select_labels import HAS_PRODUCT, SECTOR, WRONG
    for mode in ("katı", "gevşek"):
        wrong = {s: WRONG.get(s, set()) | (SECTOR.get(s, set()) if mode == "katı" else set()) for s in records}
        for v in ("v1", "v2"):
            ok = [s for s in HAS_PRODUCT if (p := records[s]["picks"][v].get("product")) and ("product", _page_key(p[0])) not in wrong[s]]
            dup = [s for s, r in records.items() if len(k := [_page_key(u) for us in r["picks"][v].values() for u in us]) != len(set(k))]
            bad = [s for s, r in records.items() if any((c, _page_key(u)) in wrong[s] for c in ("career", "about") for u in r["picks"][v].get(c, []))]
            print(f"{mode} {v}: ilk ürün sayfası doğru {len(ok)}/{len(HAS_PRODUCT)} (yanlış/boş: {sorted(set(HAS_PRODUCT) - set(ok))}) | tekrar: {dup} | yanlış kariyer/hakkımızda: {bad}")


if __name__ == "__main__":
    {"fetch": fetch, "score": score}[sys.argv[1]]()
