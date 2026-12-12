"""SQLite storage for applicant records - Create, Read, Update, Delete.

The app's "Data Management" page uses these functions. On first use the
database is seeded from the app sample (data/processed/app_sample.parquet).
"""
import sqlite3
from contextlib import contextmanager

import pandas as pd

from src import config as C

TABLE = "applications"
COLUMNS = C.RAW_FEATURES + [C.CLF_TARGET, C.REG_TARGET]


@contextmanager
def connect(db_path=C.DB_PATH):
    con = sqlite3.connect(db_path)
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db(seed_rows: int = 5000, db_path=C.DB_PATH):
    """Create the table and seed it once with sample applications."""
    with connect(db_path) as con:
        exists = con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (TABLE,)).fetchone()
        if exists:
            return
        cols_sql = ", ".join(
            f'"{c}" {"TEXT" if c in C.CATEGORICAL_RAW + [C.CLF_TARGET] else "REAL"}' for c in COLUMNS)
        con.execute(f"""CREATE TABLE {TABLE} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {cols_sql},
            source TEXT DEFAULT 'dataset',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        if C.APP_SAMPLE.exists():
            seed = pd.read_parquet(C.APP_SAMPLE).head(seed_rows)[COLUMNS]
            seed = seed.astype(object).where(seed.notna(), None)
            seed.to_sql(TABLE, con, if_exists="append", index=False)


def create(record: dict, source: str = "app", db_path=C.DB_PATH) -> int:
    record = {k: record.get(k) for k in COLUMNS}
    cols = ", ".join(f'"{c}"' for c in record) + ", source"
    marks = ", ".join("?" for _ in record) + ", ?"
    with connect(db_path) as con:
        cur = con.execute(f"INSERT INTO {TABLE} ({cols}) VALUES ({marks})", [*record.values(), source])
        return cur.lastrowid


def read(limit: int = 200, offset: int = 0, filters: dict | None = None, db_path=C.DB_PATH) -> pd.DataFrame:
    where, params = [], []
    for col, val in (filters or {}).items():
        if val not in (None, "", "All"):
            where.append(f'"{col}" = ?'); params.append(val)
    sql = f"SELECT * FROM {TABLE}"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC LIMIT ? OFFSET ?"
    with connect(db_path) as con:
        return pd.read_sql_query(sql, con, params=[*params, limit, offset])


def get(record_id: int, db_path=C.DB_PATH) -> dict | None:
    with connect(db_path) as con:
        df = pd.read_sql_query(f"SELECT * FROM {TABLE} WHERE id = ?", con, params=[record_id])
    return None if df.empty else df.iloc[0].to_dict()


def update(record_id: int, changes: dict, db_path=C.DB_PATH) -> bool:
    changes = {k: v for k, v in changes.items() if k in COLUMNS}
    if not changes:
        return False
    sets = ", ".join(f'"{k}" = ?' for k in changes) + ", updated_at = CURRENT_TIMESTAMP"
    with connect(db_path) as con:
        cur = con.execute(f"UPDATE {TABLE} SET {sets} WHERE id = ?", [*changes.values(), record_id])
        return cur.rowcount > 0


def delete(record_id: int, db_path=C.DB_PATH) -> bool:
    with connect(db_path) as con:
        return con.execute(f"DELETE FROM {TABLE} WHERE id = ?", (record_id,)).rowcount > 0


def count(db_path=C.DB_PATH) -> int:
    with connect(db_path) as con:
        return con.execute(f"SELECT COUNT(*) FROM {TABLE}").fetchone()[0]


def stats(db_path=C.DB_PATH) -> pd.DataFrame:
    with connect(db_path) as con:
        return pd.read_sql_query(
            f"SELECT {C.CLF_TARGET} AS eligibility, COUNT(*) AS n, ROUND(AVG({C.REG_TARGET}),0) AS avg_max_emi "
            f"FROM {TABLE} GROUP BY {C.CLF_TARGET}", con)
