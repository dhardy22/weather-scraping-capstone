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

    conn.close()

except sqlite3.Error as e:
    print(f"Database error: {e}")
