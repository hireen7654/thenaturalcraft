
import requests
import csv
import time
import re
from html import unescape
from html.parser import HTMLParser

# ==========================================
# CONFIGURATION
# ==========================================

BASE_URL = "https://thenaturalcraft.com"
COLLECTION_HANDLE = "shop-tallow-balms"

OUTPUT_FILE = "naturalcraft_enhanced_products.csv"

LIMIT = 250
DELAY = 1


# ==========================================
# HTML DESCRIPTION CLEANER
# ==========================================

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def get_text(self):
        return " ".join(self.parts)


def clean_html(html):
    parser = TextExtractor()
    parser.feed(html or "")
    return re.sub(r"\s+", " ", unescape(parser.get_text())).strip()


# ==========================================
# FETCH ALL COLLECTION PRODUCTS
# ==========================================

def fetch_products():

    products_by_id = {}
    page = 1

    while True:

        url = (
            f"{BASE_URL}/collections/"
            f"{COLLECTION_HANDLE}/products.json"
        )

        print(f"Fetching page {page}...")

        try:
            response = requests.get(
                url,
                params={"limit": LIMIT, "page": page},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            batch = data.get("products", [])

            if not batch:
                break

            for product in batch:
                products_by_id[product["id"]] = product

            print(f"Found {len(batch)} products")

            page += 1
            time.sleep(DELAY)

        except requests.exceptions.RequestException as error:
            print(f"Request failed: {error}")
            break

        except ValueError:
            print("Response was not valid JSON.")
            break

    return list(products_by_id.values())


# ==========================================
# CONVERT PRODUCTS INTO CSV ROWS
# ==========================================



def create_rows(products):

    rows = []

    for product in products:

        images = sorted(
            product.get("images", []),
            key=lambda img: img.get("position", 999)
        )

        variants = product.get("variants", [])
        options = product.get("options", [])

        option_names = [
            option.get("name", "")
            for option in options
        ]

        # Create a row for every variant
        for variant_index, variant in enumerate(variants):

            row = {
                "Handle": product.get("handle", ""),

                "Title": product.get("title", "") if variant_index == 0 else "",
                "Body (HTML)": product.get("body_html", "") if variant_index == 0 else "",
                "Vendor": product.get("vendor", "") if variant_index == 0 else "",
                "Product Category": "",
                "Type": product.get("product_type", "") if variant_index == 0 else "",
                "Tags": ", ".join(product.get("tags", [])) if variant_index == 0 else "",
                "Published": "TRUE" if product.get("published_at") else "FALSE",

                # OPTIONS
                "Option1 Name": option_names[0] if len(option_names) > 0 else "",
                "Option1 Value": variant.get("option1") or "Default Title",
                "Option2 Name": option_names[1] if len(option_names) > 1 else "",
                "Option2 Value": variant.get("option2") or "",
                "Option3 Name": option_names[2] if len(option_names) > 2 else "",
                "Option3 Value": variant.get("option3") or "",

                # VARIANT
                "Variant SKU": variant.get("sku") or "",
                "Variant Grams": variant.get("grams") or 0,
                "Variant Inventory Tracker": "",
                "Variant Inventory Qty": "",
                "Variant Inventory Policy": "deny",
                "Variant Fulfillment Service": "manual",
                "Variant Price": variant.get("price") or "",
                "Variant Compare At Price": variant.get("compare_at_price") or "",
                "Variant Requires Shipping": variant.get("requires_shipping"),
                "Variant Taxable": variant.get("taxable"),
                "Variant Barcode": variant.get("barcode") or "",

                # IMAGES
                "Variant Image": "",
                "Image Src": images[0].get("src", "") if variant_index == 0 and images else "",
                "Image Position": 1 if variant_index == 0 and images else "",
                "Image Alt Text": ""
            }

            rows.append(row)

        # Add remaining images as separate rows
        for image_index, img in enumerate(images[1:], start=2):

            rows.append({
                "Handle": product.get("handle", ""),
                "Image Src": img.get("src", ""),
                "Image Position": image_index,
                "Image Alt Text": ""
            })

    return rows



# ==========================================
# EXPORT CSV
# ==========================================

def export_csv(rows):

    if not rows:
        print("No products found. CSV not created.")
        return

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys()
        )

        writer.writeheader()
        writer.writerows(rows)

    print("\n========== EXPORT COMPLETE ==========")
    print(f"CSV File: {OUTPUT_FILE}")
    print(f"Total variant rows: {len(rows)}")
    print(f"Total CSV rows: {len(rows)}")

    print(
        f"Total unique products: "
        f"{len(set(r['Handle'] for r in rows if r.get('Handle')))}"
    )


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    products = fetch_products()

    print(f"\nTotal unique products fetched: {len(products)}")

    rows = create_rows(products)

    export_csv(rows)
