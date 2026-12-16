# Weather Scraping Capstone

Code the Dream, Python 100 web scraping capstone.

**Question:** How does current temperature relate to the local time of day in cities around the world?

The project scrapes current weather for world cities, cleans the data, stores it in a SQLite database, and shows it in an interactive Streamlit dashboard.

![Dashboard screenshot](images/dashboard.png)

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
3. Load the data into SQLite:
   ```
   python load_weather_db.py
   ```
   Creates `data/weather.db` with two tables, `raw_weather` and `clean_weather`, one for each CSV. It prints the row count of each table and a sample query: the warmest cities where it is currently afternoon. The database is rebuilt from the CSVs on every run, so it is not stored in the repo.
4. Open the dashboard:
   ```
   streamlit run streamlit_app.py
   ```
   Opens at http://localhost:8501. Use the sidebar to filter by continent and temperature range; all charts update to match. Stop it with Ctrl + C in the terminal.

## Cleaning steps

- Remove duplicate cities within the same scrape.
- Convert temperature (`"84 °F"`) and wind (`"8 mph"`) from text to numbers. Missing values and "Not available" become empty.
- Drop rows with no temperature.
- Turn local time (`"Thu 4:13 pm"`) into the hour of the day (0-23), then group hours into night, morning, afternoon, and evening.
  The groups are 6-hour blocks: night is 0-5 (midnight to 6 am), morning 6-11, afternoon 12-17 (noon to 6 pm), and evening 18-23. In the code these are the `pd.cut` bin edges `[-1, 5, 11, 17, 23]`; the first edge is -1 so that hour 0 (midnight) is included in night.

## Project files

| File | Purpose |
| --- | --- |
| `scrape_weather.py` | Scrapes city, continent, condition, temperature, wind, and local time with Selenium |
| `clean_weather.py` | Loads the raw CSV into pandas, cleans it, and shows before/after |
| `data/raw_weather.csv` | Raw scraped data (created by the scraper) |
| `data/clean_weather.csv` | Cleaned data (created by the cleaning script) |
| `load_weather_db.py` | Loads both CSVs into SQLite tables and runs a sample query |
| `data/weather.db` | SQLite database (created by the loader, not committed) |
| `streamlit_app.py` | Streamlit dashboard that reads `clean_weather` from the database |
| `.streamlit/config.toml` | Dashboard color theme |
| `images/dashboard.png` | Dashboard screenshot used in this README |
| `requirements.txt` | Python packages |
