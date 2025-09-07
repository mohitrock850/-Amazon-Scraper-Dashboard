import os
import time
import re
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth

# -------------- SETUP FUNCTION --------------

def create_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36")
    
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    stealth(driver,
        languages=["en-US", "en"],
        vendor="Google Inc.",
        platform="Win32",
        webgl_vendor="Intel Inc.",
        renderer="Intel Iris OpenGL Engine",
        fix_hairline=True,
    )
    return driver

# -------------- SEARCH FUNCTION --------------

def get_top_product_links(driver, search_query, top_n=3):
    search_url = f"https://www.amazon.in/s?k={search_query.replace(' ', '+')}"
    driver.get(search_url)
    time.sleep(3)
    
    links = []
    products = driver.find_elements(By.CSS_SELECTOR, "div[data-component-type='s-search-result']")[:top_n]
    for product in products:
        asin = product.get_attribute("data-asin")
        if asin:
            links.append(f"https://www.amazon.in/dp/{asin}")
    
    return links

# -------------- SCRAPE INDIVIDUAL PRODUCT FUNCTION (FULL VERSION) --------------

def scrape_product_details(driver, url):
    driver.get(url)
    wait = WebDriverWait(driver, 10)

    # Helper function to try multiple selectors until one works
    def find_with_fallbacks(selectors, attribute='text'):
        for by, selector in selectors:
            try:
                element = WebDriverWait(driver, 2).until(EC.presence_of_element_located((by, selector)))
                if attribute == 'text':
                    return element.text.strip()
                else:
                    return element.get_attribute(attribute).strip()
            except:
                continue
        return "Not Found"

    # --- Core Information ---
    title = find_with_fallbacks([ (By.ID, "productTitle") ])
    main_image = find_with_fallbacks([ (By.ID, "landingImage") ], attribute='src')

    # --- Price, MRP, Discount ---
    price = find_with_fallbacks([
        (By.CSS_SELECTOR, ".priceToPay span.a-price-whole"),
        (By.CSS_SELECTOR, "div[data-feature-name='price'] span.a-offscreen"),
    ])
    mrp = find_with_fallbacks([
        (By.CSS_SELECTOR, "span.basisPrice span[data-a-strike='true'] span.a-offscreen"),
        (By.CSS_SELECTOR, "div[data-feature-name='basisPrice'] span.a-offscreen"),
    ])
    discount = find_with_fallbacks([
        (By.CSS_SELECTOR, 'span.savingsPercentage'),
        (By.CSS_SELECTOR, '#corePriceDisplay_desktop_feature_div span.a-color-price'),
    ])

    # --- About This Item ---
    about_this_item = []
    try:
        about_elements = driver.find_elements(By.CSS_SELECTOR, "#feature-bullets ul li span.a-list-item")
        about_this_item = [item.text for item in about_elements if item.text]
    except:
        pass

    # --- Ratings & Reviews ---
    rating_text = find_with_fallbacks([ (By.CSS_SELECTOR, "span[data-hook='rating-out-of-text']") ])
    total_reviews = find_with_fallbacks([ (By.CSS_SELECTOR, "span[data-hook='total-review-count']") ])
    average_rating = find_with_fallbacks([ (By.CSS_SELECTOR, "i[data-hook='average-star-rating']") ], attribute='textContent')

    ratings_breakdown = {}
    try:
        rows = driver.find_elements(By.CSS_SELECTOR, "table#histogramTable tr")
        for row in rows:
            star_level_element = row.find_elements(By.CSS_SELECTOR, "td.a-text-right a.a-link-normal")
            percentage_element = row.find_elements(By.CSS_SELECTOR, "td.a-text-right a.a-link-normal")
            if star_level_element and percentage_element:
                star_level = star_level_element[0].get_attribute('title').split(' ')[0] + " stars"
                percentage = percentage_element[0].text.strip()
                ratings_breakdown[star_level] = percentage
    except:
        pass

    # --- Full Size Image URLs ---
    full_urls = []
    try:
        thumb_elems = driver.find_elements(By.CSS_SELECTOR, "ul.a-button-list li img")
        for img in thumb_elems:
            src = img.get_attribute("src")
            if src and "play-button" not in src and "sprite" not in src:
                full_urls.append(re.sub(r'\._[A-Z0-9,]+_\.', '._AC_SL1500_.', src))
    except:
        pass

    # --- Technical Details & Additional Information Tables ---
    technical_details = {}
    additional_info = {}
    product_details = {}
    try:
        details_section = driver.find_element(By.ID, "productDetails_feature_div")
        rows = details_section.find_elements(By.CSS_SELECTOR, "tr")
        for row in rows:
            try:
                key = row.find_element(By.TAG_NAME, "th").text.strip()
                value = row.find_element(By.TAG_NAME, "td").text.strip()
                # Differentiate based on common keys to put them in the right dictionary
                if key in ["ASIN", "Customer Reviews", "Best Sellers Rank", "Date First Available"]:
                     additional_info[key] = value
                elif key in ["Brand", "Capacity", "Cooling Power", "Special Feature", "Product Dimensions"]:
                    product_details[key] = value
                else:
                     technical_details[key] = value
            except:
                continue
    except:
        pass

    # --- Manufacturer A+ Content Images ---
    manufacturer_imgs = []
    try:
        imgs = driver.find_elements(By.CSS_SELECTOR, "div.aplus-v2 img")
        for img in imgs:
            src = img.get_attribute("data-src") or img.get_attribute("src")
            if src and "aplus-media" in src and src.startswith('https'):
                manufacturer_imgs.append(src)
    except:
        pass
    
    # --- Data Cleaning ---
    final_price = price.replace('₹', '').replace(',', '').strip() if price != "Not Found" else "Not Found"
    final_mrp = mrp.split('₹')[-1].replace(',', '').strip() if mrp != "Not Found" else "Not Found"
    
    return {
        "Title": title,
        "MainImage": main_image,
        "Price": final_price,
        "MRP": final_mrp,
        "Discount": discount,
        "RatingText": rating_text,
        "AverageRating": average_rating,
        "TotalReviews": total_reviews,
        "RatingsBreakdown": ratings_breakdown,
        "AboutThisItem": about_this_item,
        "FullSizeImageURLs": list(set(full_urls)),
        "TechnicalDetails": technical_details,
        "AdditionalInformation": additional_info,
        "ProductDetails": product_details,
        "ManufacturerImages": list(set(manufacturer_imgs)),
        "CustomerReviewSummary": {}, # This part of page is highly dynamic (JS rendered), skipping for stability
        "Variants": [], "GlanceSpecifications": {}, "SizesWithPrices": [] # Skipping for stability
    }

# -------------- MAIN FUNCTION --------------

def scrape_amazon_search_results(search_query, top_n=3, output_file="amazon_search_results.json"):
    driver = create_driver()
    all_data = []

    try:
        product_urls = get_top_product_links(driver, search_query, top_n=top_n)
        print(f"\n🔍 Found {len(product_urls)} product URLs for '{search_query}'")

        if not product_urls:
            driver.save_screenshot('debug_search_page.png')
            print(f"❌ Could not find product links. A debug screenshot was saved.")
            return

        for i, url in enumerate(product_urls, 1):
            print(f"\n➡️ Scraping Product {i}: {url}")
            data = scrape_product_details(driver, url)
            all_data.append(data)
            
            if data['Title'] != "Not Found":
                print(f"✅ Scraped: {data['Title'][:60]}...")
            else:
                driver.save_screenshot(f'debug_product_page_{i}.png')
                print(f"❌ Failed to scrape title. A debug screenshot was saved.")

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(all_data, f, ensure_ascii=False, indent=4)
        print(f"\n📁 Saved {len(all_data)} products to '{output_file}'")

    finally:
        driver.quit()

# -------------- SCRIPT EXECUTION & DASHBOARD INTEGRATION --------------

def scrape_products(search_query, top_n=3):
    if not os.path.exists('data'):
        os.makedirs('data')
    output_file = f"data/{search_query.replace(' ', '_')}.json"
    scrape_amazon_search_results(search_query, top_n, output_file)
    return output_file

if __name__ == "__main__":
    search_query = input("Enter product search query: ")
    top_n = int(input("How many top products to scrape? (e.g., 3): "))
    scrape_amazon_search_results(search_query, top_n)