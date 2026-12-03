# Weather Scraping Capstone

Code the Dream, Python 100 web scraping capstone.

**Question:** How does current temperature relate to the local time of day in cities around the world?

The project scrapes current weather for world cities, cleans the data, and (in later weeks) stores it in SQLite and shows it in a Streamlit dashboard.

## Data source and ethics

- Source: [timeanddate.com world weather](https://www.timeanddate.com/weather/), one page per continent.
- **robots.txt:** checked before scraping. The `/weather/` pages are allowed for general user agents. Sorted table URLs (`*sort*`) and `?hd=` URLs are disallowed, so the scraper does not use them; sorting is done in pandas instead.
- **Terms of use:** content is for personal, non-commercial use, and data may not be resold or redistributed. This is a class project and the scraped data is not republished.
- The scraper loads only six pages per run and pauses between pages.

## Setup

```
git clone https://github.com/dhardy22/weather-scraping-capstone.git
cd weather-scraping-capstone
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Google Chrome must be installed. WebDriver Manager downloads the matching driver on the first run.

## Run

1. Scrape the data:
   ```
   python scrape_weather.py
   ```
   Saves raw data to `data/raw_weather.csv`. Each run adds a new snapshot, so running it at different times builds up history.
2. Clean the data:
   ```
   python clean_weather.py
   ```
   Prints the data before and after cleaning, then saves `data/clean_weather.csv`.

## Cleaning steps

- Remove duplicate cities within the same scrape.
- Convert temperature (`"84 °F"`) and wind (`"8 mph"`) from text to numbers. Missing values and "Not available" become empty.
- Drop rows with no temperature.
- Turn local time (`"Thu 4:13 pm"`) into the hour of the day (0-23), then group hours into night, morning, afternoon, and evening.

## Project files

| File | Purpose |
| --- | --- |
| `scrape_weather.py` | Scrapes city, continent, condition, temperature, wind, and local time with Selenium |
| `clean_weather.py` | Loads the raw CSV into pandas, cleans it, and shows before/after |
| `data/raw_weather.csv` | Raw scraped data (created by the scraper) |
| `data/clean_weather.csv` | Cleaned data (created by the cleaning script) |
| `requirements.txt` | Python packages |
