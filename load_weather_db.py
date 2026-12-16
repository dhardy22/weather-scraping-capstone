import pandas as pd
import sqlite3

DB_FILE = "data/weather.db"
TABLES = ["raw_weather", "clean_weather"]

try:
    with sqlite3.connect(DB_FILE) as conn:
        # Load each CSV into its own table
        for table in TABLES:
            csv_file = "data/" + table + ".csv"
            df = pd.read_csv(csv_file)
            df.to_sql(table, conn, if_exists="replace", index=False)  
            print(f"Loaded {len(df)} rows into the {table} table")

        # Check the row counts in the database
        for table in TABLES:
            check = pd.read_sql_query(f"SELECT * FROM {table}", conn)
            print(f"{table}: {len(check)} rows in the database")

        # Example query: the warmest cities where it is afternoon
        sql_statement = """
        SELECT city, continent, temperature, local_time
        FROM clean_weather
        WHERE time_of_day = 'afternoon'
        ORDER BY temperature DESC
        """
        warmest = pd.read_sql_query(sql_statement, conn)
        print("\nWarmest cities in the afternoon:")
        print(warmest.head())

        # Compare time of day WITHIN each continent, so geography doesn't mix into the result
        sql_statement = """
        SELECT continent, time_of_day,
               ROUND(AVG(temperature), 1) AS avg_temp,
               COUNT(*) AS num_cities
        FROM clean_weather
        GROUP BY continent, time_of_day
        HAVING COUNT(*) >= 5
        ORDER BY continent, time_of_day
        """

        by_continent = pd.read_sql_query(sql_statement, conn)
        print("\nAverage temperature by continent and time of day:")
        print(by_continent)

    conn.close()

except sqlite3.Error as e:
    print(f"Database error: {e}")
