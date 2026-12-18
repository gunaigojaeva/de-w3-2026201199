# injection_demo.py — SQL injection nümayişi (YALNIZ lokal test bazasında, read-only)
from sqlalchemy import create_engine, text

engine = create_engine("duckdb:///dw.duckdb", connect_args={"read_only": True})


def search_vulnerable(conn, branch):
    """TƏHLÜKƏLİ: istifadəçi girişi sətrə birləşdirilir."""
    sql = (f"SELECT student_id, name, branch, plan FROM dim_student "
           f"WHERE branch = '{branch}' AND is_current")
    return conn.exec_driver_sql(sql).fetchall()


def search_safe(conn, branch):
    """TƏHLÜKƏSİZ: parametrli sorğu, giriş həmişə DATA kimi qalır."""
    sql = text("SELECT student_id, name, branch, plan FROM dim_student "
               "WHERE branch = :branch AND is_current")
    return conn.execute(sql, {"branch": branch}).fetchall()


normal = "Yasamal"
attack1 = "' OR '1'='1"
attack2 = ("' UNION SELECT 0, table_name, table_schema, table_type "
           "FROM information_schema.tables --")

with engine.connect() as conn:
    for label, value in [("normal giriş", normal),
                         ("hücum 1 (OR '1'='1)", attack1),
                         ("hücum 2 (UNION, cədvəl adları)", attack2)]:
        print(f"\n--- {label}: {value!r}")
        bad = search_vulnerable(conn, value)
        good = search_safe(conn, value)
        print(f"  TƏHLÜKƏLİ funksiya: {len(bad)} sətir qaytardı; ilk 3: {bad[:3]}")
        print(f"  TƏHLÜKƏSİZ funksiya: {len(good)} sətir qaytardı")
