
import requests                
from bs4 import BeautifulSoup    
import csv                      
from datetime import datetime    
import time                     
#Task 1: to scrap data frpm amazon.in

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept": (
        "text/html,application/xhtml+xml,"
        "application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
    ),
    "Referer": "https://www.amazon.in/",
    "DNT": "1",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

BASE_URL = "https://www.amazon.in/s?k=laptop&page={page}"

TOTAL_PAGES = 3


def scrape_page(url, page_num):
    
#fetching statuscode for 1 page
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
    except requests.exceptions.RequestException as e:
        print(f"Could not fetch page {page_num}: {e}")
        return []

    # Check the HTTP status code:
    if response.status_code != 200:
        print(f" Page {page_num} returned status {response.status_code}.")
        return []

    # Parsing HTML part
   
    soup = BeautifulSoup(response.text, "lxml")

    # Finding all product cards on the page 
   
    product_cards = soup.find_all(
        "div",
        attrs={"data-asin": True, "data-component-type": True}
    )

    products = []   

    for i in product_cards:
        # Skipping cards with an empty ASIN (they are layout placeholders)
        asin = i.get("data-asin", "").strip()
        if not asin:
            continue

        # check for ad or sponser
        
        component_type = i.get("data-component-type", "")
        result_type = "Sponsored" if component_type == "sp-sponsored-result" else "Organic"

        # fetcing title 
        title = "N/A"
        try:
            title_tag = i.find("h2")
            if title_tag:
                title = title_tag.get_text(strip=True)
        except Exception:
            pass

        # fetching Rating 
        rating = "N/A"
        try:
            rating_tag = i.find("span", class_="a-icon-alt")
            if rating_tag:
                # Extracting numeric rating
                rating_text = rating_tag.get_text(strip=True)
                rating = rating_text.split(" ")[0]   
        except Exception:
            pass

        # fetching Price 
        price = "N/A"
        try:
            price_tag = i.find("span", class_="a-price")
            if price_tag:
                offscreen = price_tag.find("span", class_="a-offscreen")
                if offscreen:
                    price = offscreen.get_text(strip=True)
        except Exception:
            pass

        # fetching Image url
        image_url = "N/A"
        try:
            img_tag = i.find("img", class_="s-image")
            if img_tag:
                image_url = img_tag.get("src", "N/A")
        except Exception:
            pass

        # final list of all details
        products.append({
            "Title": title,
            "Rating": rating,
            "Price": price,
            "Image": image_url,
            "Result_Type": result_type,
        })

    return products


def main():
    
    print("  Task1: Web Scraper")
   
  # to save details from all pages
    all_products = []   

    for j in range(1, TOTAL_PAGES + 1):
        url = BASE_URL.format(page=j)
        print(f"\nScraping page {j} of {TOTAL_PAGES} ")
        print(f"  URL: {url}")

        page_results = scrape_page(url, j)
        print(f" Found {len(page_results)} products on this page.")
        all_products.extend(page_results)

        # using sleep to avoid being a bot
        if j < TOTAL_PAGES:
            time.sleep(2)

    print(f"\nTotal products collected: {len(all_products)}")

#saving result in csv with timstamp
    time_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"amazon.in_{time_stamp}.csv"

    fieldnames = ["Title", "Rating", "Price", "Image", "Result_Type"]

    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()          #adding col names
        writer.writerows(all_products)  # adding prodct details

   

if __name__ == "__main__":
    main()
