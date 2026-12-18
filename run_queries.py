# run_queries.py — queries/ qovluğundakı .sql fayllarını işlədir, ilk sətirləri çap edir
import glob
import sys
import time

import duckdb

LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 8
con = duckdb.connect("dw.duckdb", read_only=True)
for path in sorted(glob.glob("queries/*.sql")):
    sql = open(path, encoding="utf-8").read()
    t0 = time.perf_counter()
    df = con.execute(sql).fetchdf()
    ms = (time.perf_counter() - t0) * 1000
    print(f"\n=== {path} | {len(df)} sətir | {ms:.1f} ms ===")
    print(df.head(LIMIT).to_string(index=False))
