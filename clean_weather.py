# Web scraping capstone, Week 8: clean the raw weather data
import pandas as pd

RAW_FILE = "data/raw_weather.csv"
CLEAN_FILE = "data/clean_weather.csv"

df = pd.read_csv(RAW_FILE)

# --- Before cleaning ---
print("BEFORE CLEANING")
print(df.shape)
print(df.head())
df.info()
print("Missing values per column:")
print(df.isna().sum())

# 1. Remove duplicates: the same city in the same scrape should appear only once
df = df.drop_duplicates(subset=["city", "scraped_at"])

# 2. Temperature: "84 °F" -> 84.0 (missing or "Not available" becomes NaN)
df["temperature"] = df["temperature"].str.replace("____", "")  # TODO: what text do you remove?
df["temperature"] = pd.to_numeric(df["temperature"], errors="coerce")

# 3. Wind: "8 mph" -> 8.0 (missing or "Not available" becomes NaN)
df["wind"] = df["wind"].str.replace("____", "")  # TODO: what text do you remove?
df["wind"] = pd.to_numeric(df["wind"], errors="coerce")

# 4. Drop rows with no temperature, since temperature is what we are studying
df = df.dropna(subset=["____"])  # TODO: which column must have a value?

# 5. Local time: "Thu 4:13 pm" -> hour of the day (0-23)
df["local_time"] = df["local_time"].str.split(" ", n=1).str[1]   # drop the day: "4:13 pm"
df["local_hour"] = pd.to_datetime(df["local_time"], format="%I:%M %p").dt.hour

# 6. Group hours into parts of the day
df["time_of_day"] = pd.cut(
    df["local_hour"],
    bins=[-1, 5, 11, 17, 23],
    labels=["night", "morning", "afternoon", "evening"],
)

# 7. Tidy text columns
df["condition"] = df["condition"].str.strip()
df["scraped_at"] = pd.to_datetime(df["scraped_at"])

# --- After cleaning ---
print("\nAFTER CLEANING")
print(df.shape)
print(df.head())
df.info()
print("Missing values per column:")
print(df.isna().sum())

# A first look at the question: average temperature by time of day
print("\nAverage temperature by time of day:")
print(df.groupby("time_of_day", observed=True)["temperature"].agg(["mean", "count"]).round(1))

df.to_csv(CLEAN_FILE, index=False)
print("\nSaved to", CLEAN_FILE)
