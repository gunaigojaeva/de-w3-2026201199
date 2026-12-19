1. Fakt cədvəlinin dənəvərliyi
Qərar: fact_enrollment-də 1 sətir = 1 qeydiyyat hadisəsi (events.csv-dəki bir event_id). Rədd edilən alternativ: gün × tələbə × kurs səviyyəsində əvvəlcədən toplanmış (aggregate) fakt. Səbəb: ən aşağı dənəvərlik itirilmir; istənilən toplama (ay, filial, kurs) sonradan GROUP BY ilə alınır. Eyni tələbə eyni gün eyni kursa iki dəfə yazıla bilər, toplanmış faktda bu ayrılıq itərdi. 25 000 sətir DuckDB üçün kiçik həcmdir.

2. Surroqat açar
Qərar: ölçülərdə ayrıca tam ədəd surroqat açar (student_key, course_key, branch_key); dim_date üçün ağıllı açar YYYYMMDD. Rədd edilən alternativ: fakt cədvəlində birbaşa biznes açarı (person_id, item_id) istifadə etmək. Səbəb: SCD 2-də eyni student_id-nin bir neçə versiyası olur, ona görə biznes açarı unikal deyil və fakt konkret versiyaya bağlana bilməz. Surroqat açar faktı hadisə anındakı versiyaya bağlayır. date_key = YYYYMMDD oxunaqlıdır və sıralama ilə uyğun gəlir.

3. SCD tipi
Qərar: dim_student üçün SCD tip 2 (valid_from, valid_to, is_current). İlk versiya 2026-01-01-dən başlayır, cari versiyada valid_to = 9999-12-31. Rədd edilən alternativ: SCD tip 1 (köhnə dəyəri üzərinə yazmaq). Səbəb: tələbə filialını/planını dəyişəndə keçmiş qeydiyyatlar köhnə filialda qalmalıdır; SCD 1 tarixi gəliri yeni filiala "köçürər" (5e-də fərq: Səbail +13 665.86 AZN). Dəyişməyən (eyni filial + eyni plan) sətirlər üçün yeni versiya açılmır; eyni gün iki dəyişiklik varsa fayldakı sonuncu qalib gəlir.

4. Filial ölçüsü
Qərar: branch_key faktda hadisənin baş verdiyi filialdır; tələbənin "ev" filialı dim_student.branch-dadır. Rədd edilən alternativ: filialı yalnız tələbə ölçüsündən götürmək. Səbəb: datada hadisə filialı ilə tələbənin filialı 25 000-dən 16 675 sətirdə fərqlidir; bunlar fərqli biznes sualıdır (5a hadisə filialı, 5e tələbə filialı).

5. Top-3 üçün RANK
Qərar: 5b-də RANK(). Rədd edilən alternativ: DENSE_RANK() / ROW_NUMBER(). Səbəb: gəliri bərabər olan kurslar eyni yeri bölüşür və "top-3" 3 yerdən çox sayda kurs vermir (DENSE_RANK bərabərlikdən sonra boşluq qoymadığından 4-5 kurs verə bilərdi, ROW_NUMBER bərabər kursu təsadüfi kəsərdi). Bizim datada hər ay dəqiq 3 sətir çıxdı (33 sətir / 11 ay).

6. Baza: DuckDB
Qərar: DuckDB (fayl: dw.duckdb, .gitignore-da). Rədd edilən alternativ: PostgreSQL. Səbəb: server qurmadan Codespaces-də işləyir, analitik (sütunlu) sorğular üçün sürətlidir, range() ilə dim_date bir sorğuda yaranır.
