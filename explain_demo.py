# explain_demo.py — 5f: ən yavaş sorğu üçün EXPLAIN ANALYZE indeksdən əvvəl və sonra
import glob
import statistics
import time

import duckdb

REPS = 15
con = duckdb.connect("dw.duckdb")
con.execute("DROP INDEX IF EXISTS idx_fact_course")
con.execute("DROP INDEX IF EXISTS idx_fact_date")


def median_ms(sql):
    con.execute(sql).fetchall()  # isinmə
    times = []
    for _ in range(REPS):
        t0 = time.perf_counter()
        con.execute(sql).fetchall()
        times.append((time.perf_counter() - t0) * 1000)
    return statistics.median(times)


queries = {p: open(p, encoding="utf-8").read() for p in sorted(glob.glob("queries/*.sql"))}
timings = {p: median_ms(s) for p, s in queries.items()}
print("Median vaxt (ms), indeksdən əvvəl:")
for p, ms in timings.items():
    print(f"  {p:<45}{ms:8.2f}")
slowest = max(timings, key=timings.get)
print(f"\nƏn yavaş sorğu: {slowest}")

sql = queries[slowest]
before_ms = timings[slowest]
plan_before = con.execute("EXPLAIN ANALYZE " + sql).fetchall()[0][1]
open("explain_before.txt", "w", encoding="utf-8").write(plan_before)

con.execute(open("indexes.sql", encoding="utf-8").read())
after_ms = median_ms(sql)
plan_after = con.execute("EXPLAIN ANALYZE " + sql).fetchall()[0][1]
open("explain_after.txt", "w", encoding="utf-8").write(plan_after)

print(f"\nİndeksdən əvvəl: {before_ms:.2f} ms")
print(f"İndeksdən sonra: {after_ms:.2f} ms")
print("Plan fayllarda: explain_before.txt, explain_after.txt")
print("Planda indeks istifadəsi (INDEX_SCAN):", "INDEX_SCAN" in plan_after.upper())
