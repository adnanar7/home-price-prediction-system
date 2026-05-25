

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import re

# ── Speed fix: lxml is 3-5x faster than html.parser ──────────
try:
    import lxml         
    _PARSER = "lxml"
except ImportError:
    _PARSER = "html.parser"

# ── Configuration ──────────────────────────────────────────────
START_URL    = "https://www.zameen.com/Homes/Islamabad-3-1.html"
TOTAL_PAGES  = 20
MAX_LISTINGS = 500
OUTPUT_FILE  = "zameen_islamabad.csv"

# Lowered delay — 1.0 to 2.0s saves ~40 minutes over 1000 listings
REQUEST_DELAY = (1.0, 2.0)
# ───────────────────────────────────────────────────────────────

# More headers = looks more like a real browser = less blocking
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection":      "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest":  "document",
    "Sec-Fetch-Mode":  "navigate",
    "Sec-Fetch-Site":  "none",
    "Sec-Fetch-User":  "?1",
}


def build_session():
    sess = requests.Session()
    sess.headers.update(HEADERS)
    return sess


def fetch_page(sess, url):
    try:
        resp = sess.get(url, timeout=20, allow_redirects=True)
        resp.raise_for_status()

        body = resp.text.lower()

        # Better block detection: only raise alarm when BOTH captcha
        # AND cloudflare appear — avoids false positives
        if resp.status_code == 403 or ("captcha" in body and "cloudflare" in body):
            print("   🚫 Blocked by Zameen (Cloudflare). Try again in 10-15 min or use VPN.")
            return None

        return BeautifulSoup(resp.text, _PARSER)

    except Exception as err:
        print(f"   ⚠️  Could not fetch {url} → {err}")
        return None


def wait():
    # Small random jitter makes request timing less predictable
    time.sleep(random.uniform(*REQUEST_DELAY))


def tidy(tag):
    if tag is None:
        return None
    return re.sub(r"\s+", " ", tag.get_text(" ", strip=True)).strip() or None


def find_next_page(soup, current_url):
    """3-way fallback so we never miss the next page."""

    # 1st try: <link rel="next"> in page head
    nxt_tag = soup.find("link", rel=lambda v: v and "next" in v)
    if nxt_tag and nxt_tag.get("href"):
        href = nxt_tag["href"]
        return href if href.startswith("http") else "https://www.zameen.com" + href

    # 2nd try: <a> tag with aria-label or text containing "next"
    for a in soup.find_all("a", href=True):
        label = (a.get("aria-label") or a.get_text(" ")).lower()
        if "next" in label:
            href = a["href"]
            return href if href.startswith("http") else "https://www.zameen.com" + href

    # 3rd try: increment page number in the URL directly
    match = re.search(r"-(\d+)\.html$", current_url)
    if match:
        return re.sub(r"-(\d+)\.html$",
                      f"-{int(match.group(1)) + 1}.html", current_url)
    return None


def collect_urls(sess, start, pages):
    found_urls = []
    seen       = set()
    current    = start

    for pg in range(1, pages + 1):
        print(f"📄  Scanning listing page {pg}/{pages} …")
        soup = fetch_page(sess, current)
        if soup is None:
            break

        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()
            # Fix: skip mailto, javascript, anchor links — only keep real property URLs
            if "/Property/" in href and href.startswith(("http", "/")):
                full = href if href.startswith("http") else "https://www.zameen.com" + href
                # Fix: skip share/email links that look like www.zameen.commailto:...
                if not full.startswith("https://www.zameen.com/Property/"):
                    continue
                if full not in seen:
                    seen.add(full)
                    found_urls.append(full)

        print(f"    → {len(found_urls)} unique listings collected so far")

        if len(found_urls) >= MAX_LISTINGS:
            print(f"    ✅ Reached {MAX_LISTINGS} URLs — stopping URL collection")
            break

        nxt = find_next_page(soup, current)
        if not nxt:
            print("    ℹ️  No next page found — stopping")
            break
        current = nxt
        wait()

    return found_urls


def parse_price(raw):
    if not raw:
        return None

    # Fix: replace \xa0 (non-breaking space) — Zameen uses this in prices
    txt = str(raw).replace("\xa0", " ").replace(",", "").strip()

    num = re.search(r"([\d.]+)\s*(crore|lakh|million|thousand|k\b|m\b|b\b)?", txt, re.I)
    if not num:
        return None

    val    = float(num.group(1))
    suffix = (num.group(2) or "").lower()
    multipliers = {
        "crore": 1e7, "lakh": 1e5,
        "million": 1e6, "thousand": 1e3,
        "k": 1e3, "m": 1e6, "b": 1e9,
    }
    return val * multipliers.get(suffix, 1)


def scrape_one(sess, url):
    soup = fetch_page(sess, url)
    if soup is None:
        return None

    record = {
        "price": None, "price_pkr": None,
        "location": None, "area": None,
        "bedrooms": None, "bathrooms": None,
        "property_type": None, "city": "Islamabad",
        "built_in_year": None, "parking_spaces": None,
        "servant_quarters": None, "store_rooms": None,
        "kitchens": None, "drawing_room": None,
        "dining_room": None, "study_room": None,
        "laundry_room": None, "lounge_room": None,
        "powder_room": None, "prayer_room": None,
        "floors": None, "url": url,
    }

    # Location
    loc = soup.select_one("div.c121f914 div.cd230541")
    record["location"] = tidy(loc)

    # Main details block
    block = soup.select_one("div._83bb17d1 ul._3dc8d08d")
    if block:
        for item in block.find_all("li"):
            lbl_el = item.find("span", class_="ed0db22a")
            val_el = item.find("span", class_="_2fdf7fc5")
            lbl    = tidy(lbl_el).lower() if lbl_el else ""
            val    = tidy(val_el) if val_el else tidy(item)

            if not lbl or not val:
                continue

            if "price" in lbl:
                record["price"]         = val
                record["price_pkr"]     = parse_price(val)
            elif "area"  in lbl:
                record["area"]          = val
            elif "type"  in lbl:
                record["property_type"] = val
            elif "bed"   in lbl:
                m = re.search(r"\d+", val)
                record["bedrooms"]      = int(m.group()) if m else None
            elif "bath"  in lbl:
                m = re.search(r"\d+", val)
                record["bathrooms"]     = int(m.group()) if m else None

            # aria-label fallback — catches values when label text is absent
            if val_el and val_el.has_attr("aria-label"):
                alabel = val_el["aria-label"].lower()
                if "price" in alabel and not record["price"]:
                    record["price"]     = val
                    record["price_pkr"] = parse_price(val)
                elif "area" in alabel and not record["area"]:
                    record["area"] = val
                elif "bed" in alabel and record["bedrooms"] is None:
                    m = re.search(r"\d+", val)
                    record["bedrooms"] = int(m.group()) if m else None
                elif "bath" in alabel and record["bathrooms"] is None:
                    m = re.search(r"\d+", val)
                    record["bathrooms"] = int(m.group()) if m else None

    # Price fallback — try multiple selectors
    if not record["price"]:
        for sel in [
            "span._105b8a67",
            "span._2923a568",
            "div._2923a568",
            "span[aria-label='Price']",
        ]:
            pt = soup.select_one(sel)
            if pt:
                record["price"]     = tidy(pt)
                record["price_pkr"] = parse_price(record["price"])
                break

    # ── DEBUG: if still no price, print ALL span text to find correct selector ──
    if not record["price"]:
        print("\n   🔍 DEBUG — no price found. Printing all spans with numbers:")
        for span in soup.find_all("span"):
            txt = span.get_text(" ", strip=True)
            if re.search(r"\d", txt) and len(txt) < 60:
                cls = span.get("class", [])
                print(f"      class={cls}  text='{txt}'")
        print("   🔍 DEBUG END\n")

    # Amenities section
    for section in soup.find_all("div", class_="_83bb17d1"):
        heading = section.find("h3")
        if not heading or "amenit" not in heading.get_text().lower():
            continue

        for li in section.find_all("li"):
            txt     = tidy(li) or ""
            txt_low = txt.lower()

            year = re.search(r"\b(19|20)\d{2}\b", txt)
            if year and not record["built_in_year"]:
                record["built_in_year"] = year.group()

            num = re.search(r"\d+", txt)

            if "park"    in txt_low: record["parking_spaces"]  = num.group() if num else "Yes"
            if "servant" in txt_low: record["servant_quarters"] = num.group() if num else "Yes"
            if "store"   in txt_low: record["store_rooms"]      = num.group() if num else "Yes"
            if "kitchen" in txt_low: record["kitchens"]         = num.group() if num else "Yes"
            if "drawing" in txt_low: record["drawing_room"]     = "Yes"
            if "dining"  in txt_low: record["dining_room"]      = "Yes"
            if "study"   in txt_low: record["study_room"]       = "Yes"
            if "laundry" in txt_low: record["laundry_room"]     = "Yes"
            if "lounge"  in txt_low or "sitting" in txt_low: record["lounge_room"] = "Yes"
            if "powder"  in txt_low: record["powder_room"]      = "Yes"
            if "prayer"  in txt_low or "masjid" in txt_low: record["prayer_room"] = "Yes"
            if "floor"   in txt_low:
                record["floors"] = num.group() if num else "Yes"

        break  # stop after first amenities section found

    return record


def main():
    print("=" * 55)
    print("   Zameen.com House Data Collector — Islamabad")
    print(f"   Parser: {_PARSER} | Delay: {REQUEST_DELAY[0]}–{REQUEST_DELAY[1]}s")
    print("=" * 55)

    sess = build_session()

    # Phase 1: collect URLs
    print("\n🔍  PHASE 1 — Collecting listing URLs\n")
    all_urls = collect_urls(sess, START_URL, TOTAL_PAGES)
    all_urls = all_urls[:MAX_LISTINGS]
    print(f"\n✅  Found {len(all_urls)} listings to scrape\n")

    pd.DataFrame({"url": all_urls}).to_csv("listing_urls_backup.csv", index=False)
    print("💾  URLs backed up to listing_urls_backup.csv\n")

    # Phase 2: scrape each listing
    print("🏠  PHASE 2 — Scraping individual listings\n")
    dataset = []
    skipped = 0

    for idx, url in enumerate(all_urls, 1):
        print(f"   [{idx:>4}/{len(all_urls)}]  scraping …", end=" ")
        row = scrape_one(sess, url)

        if row:
            dataset.append(row)
            if row.get("price_pkr"):
                print(f"✅  PKR {row['price_pkr']:>15,.0f} | "
                      f"{str(row['area']):<12} | "
                      f"{str(row['bedrooms'])} bed | "
                      f"{str(row['location'])[:35]}")
            else:
                skipped += 1
                print(f"⚠️  saved (no price) — {skipped} without price so far")

        # save progress every 50 rows
        if idx % 50 == 0 and dataset:
            pd.DataFrame(dataset).to_csv("progress_save.csv", index=False)
            print(f"\n   💾  Progress saved — {len(dataset)} valid rows so far\n")

        wait()

    # Final save
    if dataset:
        df = pd.DataFrame(dataset)
        df.to_csv(OUTPUT_FILE, index=False)
        print(f"\n{'='*55}")
        print(f"🎉  Done!  Saved {len(df)} listings → {OUTPUT_FILE}")
        print(f"    {skipped} listings saved without a price")
        print(f"\n📊  Column fill rates:")
        for col in df.columns:
            filled = df[col].notna().sum()
            pct    = filled / len(df) * 100
            bar    = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            print(f"    {col:<24} {bar} {pct:>5.1f}%")
        print(f"{'='*55}")
    else:
        print("\n❌  No data collected. Zameen may have blocked requests.")
        print("    Try again after 10-15 minutes or use a VPN.")


if __name__ == "__main__":
    main()
