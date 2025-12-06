import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def quick_scraper():
    print("🔥 Quick Web Scraper (BeautifulSoup Version)")
    print("--------------------------------------------")

    url = input("Enter the website URL: ").strip()
    selector = input("Enter the CSS selector to extract: ").strip()
    output = input("Enter output filename (e.g., output.csv): ").strip()
    attr = input("Enter attribute to extract (href/src/text). Leave blank for text only: ").strip()

    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
        response.raise_for_status()
    except Exception as e:
        print("❌ Error fetching the website:", e)
        return

    soup = BeautifulSoup(response.text, "html.parser")
    elements = soup.select(selector)

    if not elements:
        print("⚠ No elements found with that CSS selector.")
        return

    # Save results
    with open(output, "w", encoding="utf-8") as f:
        f.write("Result\n")
        for el in elements:
            if attr.lower() == "href":
                value = el.get("href")
                if value:
                    value = urljoin(url, value)
                f.write(str(value) + "\n")

            elif attr.lower() == "src":
                value = el.get("src")
                if value:
                    value = urljoin(url, value)
                f.write(str(value) + "\n")

            else:
                # Text only
                f.write(el.get_text(strip=True) + "\n")

    print(f"✅ Done! Extracted {len(elements)} items and saved to {output}")

quick_scraper()
