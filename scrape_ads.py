"""
scrape_ads.py

Prototype script to collect competitor ads from the Facebook Ad Library
for brands like AG1, IM8, and Loop, and save them into data/competitor_ads.csv.

DISCLAIMER:
- This script is for educational purposes only.
- Scraping may violate a website's Terms of Service or local laws.
- Always review and comply with Meta/Facebook policies before running.
- HTML structure may change at any time, so selectors might need updates.
"""

import os
import csv
import time
from typing import List, Dict

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# Brands / search terms you care about
SEARCH_TERMS = ["AG1", "IM8", "Loop"]

# How many ads per brand to keep (to limit cost + file size)
MAX_ADS_PER_BRAND = 30

# Where to store the scraped dataset
OUTPUT_PATH = os.path.join("data", "competitor_ads.csv")


def ensure_data_folder() -> None:
    """Make sure data/ folder exists."""
    os.makedirs("data", exist_ok=True)


def build_ad_library_url(term: str) -> str:
    """Build the Facebook Ads Library URL for a given search term."""
    return (
        "https://www.facebook.com/ads/library/?active_status=all"
        "&ad_type=all&country=US&search_type=keyword&source=ad_library"
        f"&term={term}"
    )


def open_ad_library(page, term: str) -> None:
    """Navigate to the Ad Library page for a given term."""
    url = build_ad_library_url(term)
    print(f"[Scraper] Navigating to Ad Library for: {term}")
    page.goto(url, wait_until="networkidle")
    # Extra sleep to allow dynamic content to render
    time.sleep(5)


def accept_cookies_if_needed(page) -> None:
    """Try to accept cookie banners if they appear."""
    try:
        selectors = [
            "button:has-text('Allow all cookies')",
            "button:has-text('Accept All')",
            "button:has-text('Accept all cookies')",
        ]
        for sel in selectors:
            btns = page.locator(sel)
            if btns.count() > 0:
                print(f"[Scraper] Clicking cookie button: {sel}")
                btns.first.click()
                time.sleep(2)
                break
    except Exception:
        # Don't fail scraping if cookie popup handling fails
        pass


def scroll_to_load_ads(page, max_scrolls: int = 10) -> None:
    """Scroll down to trigger lazy loading of more ads."""
    print("[Scraper] Scrolling to load more ads...")
    for i in range(max_scrolls):
        page.mouse.wheel(0, 3000)
        time.sleep(2)


def extract_ads_from_page(page, brand: str) -> List[Dict[str, str]]:
    """
    Extract ad information from the currently loaded Ad Library page.

    This is heuristic and may need updating if Facebook changes layout.
    """
    ads: List[Dict[str, str]] = []

    ad_cards = page.locator("[data-ad-preview='1']")
    count = ad_cards.count()
    print(f"[Scraper] Found {count} ad cards for brand: {brand}")

    for i in range(count):
        if len(ads) >= MAX_ADS_PER_BRAND:
            break

        card = ad_cards.nth(i)

        # Primary text (ad body)
        primary_text = ""
        try:
            primary_text = card.locator("span").nth(0).inner_text(timeout=2000)
        except PlaywrightTimeoutError:
            primary_text = ""
        except Exception:
            primary_text = ""

        # Headline (often bold)
        headline = ""
        try:
            headline = card.locator("strong").nth(0).inner_text(timeout=2000)
        except PlaywrightTimeoutError:
            headline = ""
        except Exception:
            headline = ""

        # CTA (try a few common labels)
        cta = ""
        try:
            cta_labels = [
                "Learn More",
                "Shop Now",
                "Sign Up",
                "Subscribe",
                "Get Offer",
                "Order Now",
            ]
            for label in cta_labels:
                btn = card.locator(f"text={label}")
                if btn.count() > 0:
                    cta = label
                    break
        except Exception:
            cta = ""

        # Rough guess ad type: video if <video> found, otherwise image
        ad_type = "image"
        try:
            if card.locator("video").count() > 0:
                ad_type = "video"
        except Exception:
            pass

        ads.append(
            {
                "brand": brand,
                "ad_type": ad_type,
                "primary_text": primary_text.strip(),
                "headline": headline.strip(),
                "cta": cta.strip(),
            }
        )

    return ads


def scrape_brand_ads(brand: str) -> List[Dict[str, str]]:
    """Open a browser, load Ad Library, and scrape ads for a single brand."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        open_ad_library(page, brand)
        accept_cookies_if_needed(page)
        scroll_to_load_ads(page, max_scrolls=8)

        ads = extract_ads_from_page(page, brand)

        browser.close()
        return ads


def write_ads_to_csv(all_ads: List[Dict[str, str]], output_path: str) -> None:
    """Write all collected ads into a single CSV file."""
    if not all_ads:
        print("[Scraper] No ads collected. CSV not written.")
        return

    fieldnames = ["brand", "ad_type", "primary_text", "headline", "cta"]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_ads)

    print(f"[Scraper] Wrote {len(all_ads)} ads → {output_path}")


def main() -> None:
    """Entry point for the scraper."""
    ensure_data_folder()

    all_ads: List[Dict[str, str]] = []

    for term in SEARCH_TERMS:
        try:
            print(f"[Scraper] Scraping brand: {term}")
            brand_ads = scrape_brand_ads(term)
            all_ads.extend(brand_ads)
        except Exception as e:
            print(f"[Scraper] Error while scraping {term}: {e}")

    write_ads_to_csv(all_ads, OUTPUT_PATH)


if __name__ == "__main__":
    main()
