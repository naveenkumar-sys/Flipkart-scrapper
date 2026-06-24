import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import re 

def scrape_flipkart_multi_page(start_page=1, end_page=24):
    print("Initializing Self-Healing Multi-Page Chrome Engine...")
    
    options = uc.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    # Initialize driver with your version-lock fix
    driver = uc.Chrome(options=options, version_main=136)
    
    all_mobile_data = []
    base_url = "https://www.flipkart.com/search?q=mobiles&otracker=search&otracker1=search&marketplace=FLIPKART&as-show=on&as=off"
    
    try:
        # Loop through pages 1 to 24 sequentially
        for page_num in range(start_page, end_page + 1):
            # Append the dynamic page parameter to the target URL
            page_url = f"{base_url}&page={page_num}"
            print(f"\n [Page {page_num}/{end_page}] Requesting: {page_url}")
            
            driver.get(page_url)
            time.sleep(6)  # Wait for full dynamic page data assets to unpack
            
            soup = BeautifulSoup(driver.page_source, "html.parser") #get complete page  html 
            page_items_count = 0
            print(soup)
            
            # Universal link-map tracking logic
            all_links = soup.find_all("a", href=True) #get all links beacuse the link contains href AND PRODUCT LINK
            processed_urls = set() #avoid duplicates from same page links
            # print("all_links", all_links) #stored as List

            for link in all_links:
                href = link['href'] #get href url for each product link
                if "/p/" in href and href not in processed_urls:
                    processed_urls.add(href)
                    
                    card = link.find_parent("div") #check if link has parent div
                    if not card:
                        card = link #if not, use the link itself
                    # print("card", card)  #give first card for each link (contains all info like container div)
                    try:
                        # 1. Extract Name
                        name = "N/A"
                        img_tag = card.find("img", alt=True)
                        print("img_tag", img_tag)
                        if img_tag and len(img_tag['alt']) > 10:
                            name = img_tag['alt'].strip()
                        else:
                            for tag in ['div', 'span', 'p', 'a']:
                                found = card.find(tag)
                                if found and len(found.text.strip()) > 15 and "gb" in found.text.lower():
                                    name = found.text.strip()
                                    break

                        # 2. Extract Price via Regex pattern scanner
                        price = "N/A"
                        card_text = card.get_text(separator=" ")
                        price_match = re.search(r'₹[0-9,]+', card_text)
                        if price_match:
                            price = price_match.group(0)
                        
                        # 3. Extract Specs
                        description = "N/A"
                        ul_element = card.find("ul")
                        if ul_element:
                            description = ", ".join([li.text.strip() for li in ul_element.find_all("li")])
                        
                        # Save unique items to master list
                        if name != "N/A" and name not in [item['Name'] for item in all_mobile_data]: #all mobile name will created as List here wo we check nam no in give list
                            all_mobile_data.append({
                                "Name": name,
                                "Price": price if price != "N/A" else "Check Site",
                                "Description/Specs": description
                            })
                            page_items_count += 1
                    except Exception:
                        continue
            
            print(f"Successfully parsed {page_items_count} new mobiles from Page {page_num}.")
            
            # Anti-ban rest step before hitting the next page
            print("Sleeping for 2 seconds to mimic human browsing...")
            time.sleep(2)
            
    finally:
        driver.quit()  # Clean up memory buffers safely
        
    return all_mobile_data

# Execute the pagination scraper sequence across pages 1 to 24
scraped_mobiles = scrape_flipkart_multi_page(start_page=1, end_page=24)

if scraped_mobiles:
    df = pd.DataFrame(scraped_mobiles)
    print("\n--- Master Dataset Summary ---")
    print(df.head()) 
    
    # Save the huge accumulated list into a single clean CSV spreadsheet
    df.to_csv("flipkart_mobiles_all_pages.csv", index=False, encoding="utf-8")
    print(f"\nComplete Success! Combined data saved to 'flipkart_mobiles_all_pages.csv'.")
    print(f"Total unique phones harvested across all pages: {len(df)}")
else:
    print("Failed to parse data grids. Check your terminal connection parameters.")
