"""One-time migration from SQL Server Express (HealthAI) to MySQL (kurexa)."""

import json
import os

import pymysql
from sqlalchemy import create_engine, text


SOURCE_URL = (
    "mssql+pyodbc://localhost\\SQLEXPRESS/HealthAI"
    "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "admin")
TARGET_URL = (
    f"mysql+pymysql://root:{MYSQL_PASSWORD}@localhost:3306/kurexa?charset=utf8mb4"
)
TABLE_ORDER = (
    "users",
    "feature_flags",
    "symptom_checks",
    "diagnosed_conditions",
    "home_remedies",
    "doctor_recommendations",
)


def main():
    source = create_engine(SOURCE_URL, fast_executemany=True)
    target = create_engine(TARGET_URL, pool_pre_ping=True)

    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    import config
    from db.models import init_db

    target_engine = init_db(config.DATABASE_URL)

    counts = {}
    with source.connect() as src_conn, target_engine.begin() as dst_conn:
        for table in TABLE_ORDER:
            rows = [dict(row._mapping) for row in src_conn.execute(text(f"SELECT * FROM [{table}]"))]

            if not rows:
                counts[table] = 0
                continue

            if table == "doctor_recommendations":
                for row in rows:
                    nearby = row.get("nearby_doctors")
                    if isinstance(nearby, str):
                        try:
                            nearby = json.loads(nearby)
                        except json.JSONDecodeError:
                            nearby = None
                    elif nearby is None:
                        nearby = []
                    row["nearby_doctors"] = json.dumps(nearby if nearby is not None else [], ensure_ascii=False)

            dst_conn.execute(text("SET FOREIGN_KEY_CHECKS=0"))
            dst_conn.execute(text(f"DELETE FROM `{table}`"))

            columns = list(rows[0].keys())
            insert_columns = ", ".join(f"`{column}`" for column in columns)
            values = ", ".join(f":{column}" for column in columns)
            dst_conn.execute(text(f"INSERT INTO `{table}` ({insert_columns}) VALUES ({values})"), rows)
            counts[table] = len(rows)

        dst_conn.execute(text("SET FOREIGN_KEY_CHECKS=1"))

    target_engine.dispose()
    source.dispose()

    print("Migration complete:")
    for table, count in counts.items():
        print(f"  {table}: {count} rows")


if __name__ == "__main__":
    main()
