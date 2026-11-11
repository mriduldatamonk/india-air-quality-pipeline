
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = PROJECT_ROOT / "data/processed/air_quality.duckdb"
SQL_PATH = PROJECT_ROOT / "sql/silver/validate_silver_measurements.sql"

con = duckdb.connect(str(DATABASE_PATH), read_only=True)

try:
    sql_query = SQL_PATH.read_text(encoding="utf-8")

    # Split the SQL file into individual queries.
    queries = [
        query.strip()
        for query in sql_query.split(";")
        if query.strip()
    ]

    for index, query in enumerate(queries, start=1):
        print(f"\nVALIDATION CHECK {index}")
        print("=" * 50)

        result = con.execute(query)

        columns = [item[0] for item in con.description]
        rows = result.fetchall()

        for row in rows:
            for column, value in zip(columns, row):
                print(f"{column}: {value}")

finally:
    con.close()
