# load.py — CSV -> DuckDB ulduz sxemi (SQLAlchemy, parametrli sorğular)
import csv
import os
from bisect import bisect_right
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import create_engine, text

SID = 2026201199
PREFIX = "onlayn_kurs"
DB_FILE = "dw.duckdb"
START_OF_DATA = date(2026, 1, 1)   # SCD 2-də ilk versiyanın valid_from-u
OPEN_END = date(9999, 12, 31)      # cari versiya üçün valid_to


def read_csv(kind):
    with open(f"{PREFIX}_{kind}_{SID}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def run_schema(conn):
    with open("schema.sql", encoding="utf-8") as f:
        sql = f.read()
    for stmt in sql.split(";"):
        # yalnız şərh olan parçaları atırıq
        lines = [ln for ln in stmt.splitlines() if not ln.strip().startswith("--")]
        body = "\n".join(lines).strip()
        if body:
            conn.exec_driver_sql(body)


def build_student_versions(people, changes):
    """SCD 2: hər tələbə üçün versiyalar siyahısı (Python-da hesablanır)."""
    # eyni tələbə + eyni tarix: faylda sonra gələn dəyişiklik qalib gəlir
    last_per_day = {}
    for row in changes:
        last_per_day[(int(row["person_id"]), row["changed_at"])] = row
    by_person = {}
    for (pid, changed_at), row in sorted(last_per_day.items()):
        by_person.setdefault(pid, []).append((date.fromisoformat(changed_at), row))

    versions = []  # dict-lər: student_id, name, branch, plan, valid_from, valid_to
    for p in people:
        pid = int(p["person_id"])
        cur = {"student_id": pid, "name": p["name"], "branch": p["branch"],
               "plan": p["plan"], "valid_from": START_OF_DATA, "valid_to": OPEN_END}
        chain = [cur]
        for changed_at, row in by_person.get(pid, []):
            if row["new_branch"] == cur["branch"] and row["new_plan"] == cur["plan"]:
                continue  # faktiki dəyişiklik yoxdur — yeni versiya açmırıq
            cur["valid_to"] = changed_at
            cur = {"student_id": pid, "name": p["name"], "branch": row["new_branch"],
                   "plan": row["new_plan"], "valid_from": changed_at, "valid_to": OPEN_END}
            chain.append(cur)
        versions.extend(chain)
    return versions


def main():
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    engine = create_engine(f"duckdb:///{DB_FILE}")

    people = read_csv("people")
    items = read_csv("items")
    events = read_csv("events")
    changes = read_csv("changes")

    with engine.begin() as conn:
        run_schema(conn)

        # --- dim_branch ---
        names = sorted({r["branch"] for r in people} | {r["branch"] for r in events}
                       | {r["new_branch"] for r in changes})
        branch_key = {n: i for i, n in enumerate(names, start=1)}
        conn.execute(
            text("INSERT INTO dim_branch (branch_key, branch_name) VALUES (:k, :n)"),
            [{"k": k, "n": n} for n, k in branch_key.items()],
        )

        # --- dim_course ---
        course_key = {}
        rows = []
        for i, r in enumerate(items, start=1):
            course_key[int(r["item_id"])] = i
            rows.append({"k": i, "cid": int(r["item_id"]), "t": r["title"],
                         "c": r["category"], "p": Decimal(r["price"])})
        conn.execute(
            text("INSERT INTO dim_course (course_key, course_id, title, category, price) "
                 "VALUES (:k, :cid, :t, :c, :p)"), rows)
        price_of = {int(r["item_id"]): Decimal(r["price"]) for r in items}

        # --- dim_date (data aralığına görə, bir INSERT ... SELECT ilə) ---
        all_dates = [date.fromisoformat(r["event_date"]) for r in events]
        all_dates += [date.fromisoformat(r["changed_at"]) for r in changes]
        d_start, d_end = min(all_dates), max(all_dates)
        conn.execute(
            text("""
                INSERT INTO dim_date
                SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), d,
                       year(d), quarter(d), month(d), monthname(d), day(d), isodow(d)
                FROM (SELECT CAST(r AS DATE) AS d
                      FROM range(CAST(:d1 AS DATE), CAST(:d2 AS DATE), INTERVAL 1 DAY) AS t(r))
            """),
            {"d1": d_start, "d2": d_end + timedelta(days=1)},
        )

        # --- dim_student (SCD 2) ---
        versions = build_student_versions(people, changes)
        by_student = {}
        for key, v in enumerate(versions, start=1):
            v["key"] = key
            v["is_current"] = v["valid_to"] == OPEN_END
            by_student.setdefault(v["student_id"], []).append(v)
        conn.execute(
            text("INSERT INTO dim_student (student_key, student_id, name, branch, plan, "
                 "valid_from, valid_to, is_current) "
                 "VALUES (:key, :student_id, :name, :branch, :plan, :valid_from, :valid_to, :is_current)"),
            versions,
        )

        # --- fact_enrollment ---
        starts = {sid_: [v["valid_from"] for v in vs] for sid_, vs in by_student.items()}
        facts = []
        for e in events:
            pid, iid, qty = int(e["person_id"]), int(e["item_id"]), int(e["quantity"])
            d = date.fromisoformat(e["event_date"])
            # hadisə tarixində qüvvədə olan versiya: valid_from <= d < valid_to
            idx = bisect_right(starts[pid], d) - 1
            facts.append({
                "id": int(e["event_id"]),
                "sk": by_student[pid][idx]["key"],
                "ck": course_key[iid],
                "dk": int(d.strftime("%Y%m%d")),
                "bk": branch_key[e["branch"]],
                "q": qty,
                "rev": (price_of[iid] * qty).quantize(Decimal("0.01")),
            })
        conn.execute(
            text("INSERT INTO fact_enrollment (enrollment_id, student_key, course_key, "
                 "date_key, branch_key, quantity, revenue) "
                 "VALUES (:id, :sk, :ck, :dk, :bk, :q, :rev)"),
            facts,
        )

    # --- sətir sayları (hesabat üçün) ---
    with engine.connect() as conn:
        print(f"{'cədvəl':<18}{'sətir':>8}")
        for t in ["dim_date", "dim_branch", "dim_course", "dim_student", "fact_enrollment"]:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar_one()
            print(f"{t:<18}{n:>8}")
        print("changes.csv sətir sayı:", len(changes))


if __name__ == "__main__":
    main()