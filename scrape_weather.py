# Web scraping capstone, Week 8: scrape current weather for world cities
# Source: https://www.timeanddate.com/weather/ (checked robots.txt and terms: personal, non-commercial use)
import csv
import os
from datetime import datetime
from time import sleep

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, WebDriverException

BASE_URL = "https://www.timeanddate.com/weather/?continent="
CONTINENTS = ["africa", "asia", "australasia", "europe", "namerica", "samerica"]
RAW_FILE = "data/raw_weather.csv"


def get_page_with_retries(driver, url, max_attempts=3):
    # Retry pattern from the lesson: try a few times, waiting longer each time
    for attempt in range(1, max_attempts + 1):
        try:
            driver.get(url)
            return True
        except (TimeoutException, WebDriverException) as e:
            print(f"Attempt {attempt} failed: {type(e).__name__}")
            if attempt < max_attempts:
                sleep(2 * attempt)
    print(f"Giving up on {url}")
    return False


def get_cell_text(row, selector):
    # find_elements returns an empty list instead of raising an error,
    # so a missing tag becomes None instead of crashing the program
    cells = row.find_elements(By.CSS_SELECTOR, selector)
    if len(cells) == 0:
        return None
    return cells[0].text.strip()


# Run Chrome without a window, and send a normal browser user-agent header
options = webdriver.ChromeOptions()
options.add_argument("--headless")
options.add_argument("--window-size=1920,1080")
options.add_argument(
    "--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)

results = []
seen_cities = set()  # avoid saving the same city twice
scraped_at = datetime.now().strftime("%Y-%m-%d %H:%M")

try:
    for continent in CONTINENTS:
        url = BASE_URL + continent
        print("Scraping", url)
        if not get_page_with_retries(driver, url):
            continue

        rows = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
        print("  rows found:", len(rows))

        for row in rows:
            city = get_cell_text(row, "td.tad-weather-table__city-cell")
            condition = get_cell_text(row, "span.tad-weather-table__conditions-text")
            temperature = get_cell_text(row, "td.tad-weather-table__temperature-cell")
            wind = get_cell_text(row, "td.tad-weather-table__wind-cell")
            local_time = get_cell_text(row, "span.tad-weather-table__row-time-value")

            if city is None or city in seen_cities:
                continue
            seen_cities.add(city)

            results.append({
                "city": city,
                "continent": continent,
                "condition": condition,
                "temperature": temperature,
                "wind": wind,
                "local_time": local_time,
                "scraped_at": scraped_at,
            })

        sleep(3)  # pause between pages so we don't overload the site

finally:
    driver.quit()

print("Total cities:", len(results))

# Save the raw data (no cleaning yet). Append if the file already exists,
# so running the scraper again later builds up history.
file_exists = os.path.exists(RAW_FILE)
with open(RAW_FILE, "a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["city", "continent", "condition", "temperature", "wind", "local_time", "scraped_at"])
    if not file_exists:
        writer.writeheader()
    writer.writerows(results)
print("Saved to", RAW_FILE)
