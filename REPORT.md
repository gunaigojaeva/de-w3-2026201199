Həftə 3 — Ulduz sxemi və analitik SQL · Hesabat
Tələbə ID: 2026201199 · Qrup: M656a · Baza: DuckDB + SQLAlchemy

1. Domen təhlili
python gen_w3.py 2026201199 → Domen: onlayn_kurs (tələbə, kurs, qeydiyyat); filiallar: ['Səbail', 'Binəqədi', 'Yasamal']

Onlayn kurs platformasında tələbələr (800 nəfər) üç filialdan birinə bağlıdır və standart və ya premium plandadır. Tələbə 300 kursdan birinə (kateqoriya A–D, qiymət 2–40 AZN) qeydiyyatdan keçir; bir qeydiyyatda 1–4 yer (quantity) alına bilər və gəlir = qiymət × quantity. 2026-cı ilin yanvar–noyabr aylarında 25 000 qeydiyyat baş verib. İl ərzində bəzi tələbələr filialını və ya planını dəyişib (69 dəyişiklik qeydi), ona görə hesabatlar dəyişikliyin tarixini nəzərə almalıdır.

Dənəvərlik: fact_enrollment-də bir sətir bir qeydiyyat hadisəsidir (bir event_id: hansı tələbə, hansı kurs, hansı gün, hansı filialda, neçə yer).

2. Sxem
Əl ilə çəkilmiş sxem: schema_photo.jpg
Kodla sxem (Mermaid): SCHEMA.md
DDL: schema.sql — 4 ölçü (dim_date, dim_student, dim_course, dim_branch) + fact_enrollment; PK/FK, NOT NULL, CHECK (quantity BETWEEN 1 AND 4, price > 0, plan IN (...), valid_to > valid_from və s.).
3. Yükləmə (load.py)
Bütün INSERT-lər SQLAlchemy text() ilə parametrlidir (:k, :n, ...). dim_date data aralığına görə (2026-01-01 → 2026-11-28) DuckDB range() ilə bir INSERT … SELECT ilə doldurulur.

cədvəl	sətir
dim_date	332
dim_branch	3
dim_course	300
dim_student	851
fact_enrollment	25 000
(changes.csv)	69
4. SCD tip 2
69 dəyişiklik qeydindən 51-i faktiki dəyişiklikdir (qalanları eyni filial+plan və ya eyni gündə təkrar), ona görə dim_student = 800 + 51 = 851 sətir; 50 tələbənin birdən çox versiyası var. Hər fakt sətri hadisə tarixində qüvvədə olan versiyaya (valid_from <= event_date < valid_to) bağlanır.

Ən çox dəyişən tələbə (queries/04_scd2_most_changed.sql):

 student_key  student_id       name  branch     plan valid_from   valid_to  is_current
         309         290 tələbə_290 Yasamal  premium 2026-01-01 2026-10-01       False
         310         290 tələbə_290 Yasamal standart 2026-10-01 2026-11-01       False
         311         290 tələbə_290  Səbail standart 2026-11-01 9999-12-31        True
5. Analitik sorğular
a. Filial üzrə aylıq qeydiyyat sayı və gəlir (CTE) — queries/05a_monthly_branch.sql (33 sətir)
branch_name  year  month  enrollment_cnt  revenue
   Binəqədi  2026      1             721 37383.08
   Binəqədi  2026      2             767 37954.14
   Binəqədi  2026      3             807 41908.68
   Binəqədi  2026      4             724 36748.43
   Binəqədi  2026      5             745 38223.11
   Binəqədi  2026      6             801 41785.26
b. Hər ayın top-3 kursu (RANK) — queries/05b_top3_courses.sql (33 sətir)
 year  month  rnk    title  revenue
 2026      1    1 kurs_156  1436.64
 2026      1    2  kurs_71  1308.30
 2026      1    3 kurs_212  1291.62
 2026      2    1 kurs_288  1427.40
 2026      2    2 kurs_194  1339.03
 2026      2    3  kurs_28  1307.60
RANK seçildi: bərabər gəlirli kurslar eyni yeri alır, top-3 isə 3 yerdən artıq yer vermir (DENSE_RANK bərabərlikdən sonra boşluq qoymur və daha çox kurs qaytara bilərdi). Ətraflı: DECISIONS.md §5.

c. Filial üzrə aylıq artım faizi (LAG) — queries/05c_growth_pct.sql (33 sətir)
branch_name  year  month  revenue  prev_revenue  growth_pct
   Binəqədi  2026      1 37383.08           NaN         NaN
   Binəqədi  2026      2 37954.14      37383.08        1.53
   Binəqədi  2026      3 41908.68      37954.14       10.42
   Binəqədi  2026      4 36748.43      41908.68      -12.31
   Binəqədi  2026      5 38223.11      36748.43        4.01
   Binəqədi  2026      6 41785.26      38223.11        9.32
Hər filialın ilk ayında prev_revenue yoxdur, ona görə artım NULL-dır.

d. Heç vaxt istifadə olunmamış kurslar (anti-join) — queries/05d_never_enrolled_courses.sql
Empty DataFrame
Columns: [course_key, course_id, title, category, price]
Index: []
Nəticə 0 sətir: 25 000 qeydiyyat 300 kurs arasında paylandığı üçün hər kurs ən azı bir dəfə alınıb. LEFT JOIN … WHERE f.enrollment_id IS NULL anti-join modelidir; boş nəticə datanın xüsusiyyətidir, sorğunun səhvi deyil.

e. Filial üzrə gəlir: SCD 2 vs SCD 1 — queries/05e_scd2_vs_scd1.sql
  branch  scd2_revenue  scd1_revenue     diff
Binəqədi     457194.88     452805.09 -4389.79
  Səbail     428666.29     442332.15 13665.86
 Yasamal     396295.56     387019.49 -9276.07
Fərqlərin cəmi 0-dır (−4389.79 + 13665.86 − 9276.07 = 0): ümumi gəlir (1 282 156.73 AZN) dəyişmir, sadəcə SCD 1-də filialını dəyişən tələbələrin keçmiş gəliri yeni (cari) filiala köçür. SCD 1-də Səbail +13 665.86 AZN artıq göstərir, yəni filial dəyişən tələbələrin keçmiş gəlirinin xalis axını Səbailə doğrudur. Maliyyə/keçmiş dövr hesabatı üçün SCD 2 düzgündür (gəlir harada qazanılıbsa orada qalır); filial müdirinin "indi mənim tələbələrim nə qədər gəlir gətirib" sualı üçün SCD 1 məntiqlidir.

f. EXPLAIN ANALYZE (explain_demo.py, indexes.sql)
Ən yavaş sorğu (15 təkrarın medianı ilə): 05b_top3_courses.sql. İndeks: CREATE INDEX idx_fact_course ON fact_enrollment (course_key); CREATE INDEX idx_fact_date ON fact_enrollment (date_key);

Total Time	Plan
İndeksdən əvvəl (explain_before.txt)	14.7 ms	Sequential Scan + Hash Join
İndeksdən sonra (explain_after.txt)	9.4 ms	Sequential Scan + Hash Join (dəyişmədi)
Nəticə: plan dəyişmədi — DuckDB indeksi istifadə etmədi (INDEX_SCAN = False). Vaxt fərqi keş/ölçmə səsidir (median ölçmədə 9.0 → 9.4 ms). Səbəb: DuckDB sütunlu bazadır, bütün cədvəli toplayan (aggregate) sorğularda Hash Join + sequential scan ən sürətli yoldur; ART indeksi yalnız çox seçici filtrlərdə (WHERE course_key = 42 kimi) və unikal məhdudiyyətlərdə kömək edir. PostgreSQL-də isə B-tree indeks selektiv WHERE şərtlərində fərq yaradardı.

6. SQL injection (injection_demo.py, yalnız lokal dw.duckdb, read-only)
Giriş	Sətir birləşdirmə (təhlükəli)	Parametrli (:branch)
Yasamal	243	243
' OR '1'='1	800 (bütün tələbələr)	0
' UNION SELECT 0, table_name, ... FROM information_schema.tables --	5 (cədvəl adları sızdı)	0
Parametrli sorğuda giriş həmişə dəyər (data) kimi ötürülür, SQL kodunun bir hissəsinə çevrilmir.

7. Maraqlı məsləhətlərdən sınadıqlarım
Mermaid erDiagram (SCHEMA.md): sxem kod kimi Git-də saxlanır və GitHub onu avtomatik çəkir — dəyişiklik edəndə diff-də görünür.
dim_date bir sorğu ilə (range()): bütün tarixləri Python dövrü olmadan bir INSERT … SELECT ilə yaratmaq həm qısa, həm də sürətlidir.
SCD 1 vs SCD 2 sualı: eyni hesabat fərqli rəqəm verir, çünki SCD 1 keçmişi cari vəziyyətlə yenidən yazır; mühasibat üçün SCD 2, cari əməliyyat rəhbəri üçün SCD 1.
8. Necə işə salmaq
pip install duckdb duckdb-engine sqlalchemy pandas
python gen_w3.py 2026201199
python load.py
python run_queries.py > query_results.txt
python explain_demo.py
python injection_demo.py
