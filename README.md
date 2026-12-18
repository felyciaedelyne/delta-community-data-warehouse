# Dashboard & Data Warehouse BI - Delta Community Credit Union

Implementasi proyek *Business Intelligence and Data Warehousing* (BI/DW) untuk studi kasus **Delta Community Credit Union**. Proyek ini mengintegrasikan proses ETL (*Extract, Transform, Load*), pemodelan *Data Warehouse* berpola **Fact Constellation (3 Star Schema)** dengan **5 Conformed Dimensions**, kueri analitik **OLAP** berbasis MySQL, serta **Dashboard BI interaktif** menggunakan Streamlit dan Plotly.

> **Deskripsi Singkat (untuk GitHub / Google Drive):**  
> Proyek *end-to-end* Business Intelligence & Data Warehousing untuk studi kasus Delta Community Credit Union yang mencakup pipeline ETL & pembersihan data, tokenisasi PII (SHA-256), model *Fact Constellation* (3 tabel fakta & 5 *conformed dimensions*), kueri SQL OLAP, serta *dashboard* interaktif 5 halaman berbasis Streamlit dan Plotly untuk periode 2023–2025.

---

## Fitur Utama

1. **Proses ETL & Pembersihan Data Otomatis**
   - Menangani 7 file CSV sumber mentah (periode 36 bulan: Januari 2023–Desember 2025).
   - Membersihkan 6 jenis anomali kualitas data: duplikasi `member_id`, nilai `branch_code` kosong (*null*), format tanggal campuran (`YYYY-MM-DD` & `DD/MM/YYYY`), penulisan `status` tidak seragam, saldo deposit negatif, serta *orphan key* (termasuk pemulihan rekening `MEM999999`).
   - Melindungi data pribadi nasabah (*PII Tokenization*) pada kolom `full_name` dan `national_id` menggunakan hash `SHA-256` berawalan `TKN-`.
2. **Model Data Warehouse (*Fact Constellation*)**
   - **5 *Conformed Dimensions*:** `dim_date`, `dim_branch`, `dim_product`, `dim_member`, dan `dim_account`.
   - **3 *Fact Tables*:** `fact_membership`, `fact_deposit`, dan `fact_lending`.
   - Mendukung 15 KPI utama, termasuk KPI lintas subjek (*Loan-to-Deposit Ratio*, *Average Balance per Member*, dan *Share of Members with Both Products*).
3. **Dashboard BI Interaktif (5 Halaman)**
   - **Overview:** Ringkasan eksekutif 5 KPI utama, tren simpanan vs pinjaman, sebaran wilayah, *attrition*, dan komposisi produk.
   - **Membership:** Analisis pertumbuhan anggota baru vs penutupan, *attrition rate* per kelompok usia dan cabang, serta produk per anggota.
   - **Deposit:** Tren pertumbuhan saldo per produk (*stacked area*) dan tabel *pivot* saldo simpanan per wilayah.
   - **Business Lending:** Kinerja *funnel* pengajuan pinjaman, *approval rate*, *days to fund* per cabang, serta *delinquency rate* per produk.
   - **Cross-Subject:** Analisis hubungan lintas lini melalui *Loan-to-Deposit Ratio* (LDR) dan penetrasi anggota dengan kedua produk (*Both Products*).
4. **Analisis OLAP (Dashboard & SQL)**
   - Mendukung operasi **Roll-up**, **Drill-down**, **Slice**, **Dice**, dan **Pivot** baik melalui filter interaktif di Streamlit maupun kueri SQL langsung di MySQL.

---

## Struktur Direktori

```text
Dashboard BIDW Delta Community/
├── components/
│   ├── filters.py                # Komponen filter global OLAP (Granularity, Tahun, Region, Branch, Category, Age Band)
│   ├── sidebar.py                # Navigasi bilah samping untuk 5 halaman dashboard
│   └── ui.py                     # Komponen kartu KPI dan gaya antarmuka
├── views/
│   ├── overview.py               # Halaman Overview
│   ├── membership.py             # Halaman Membership
│   ├── deposit.py                # Halaman Deposit
│   ├── lending.py                # Halaman Business Lending
│   └── cross_subject.py          # Halaman Cross-Subject
├── data/
│   ├── branch_master.csv         # Master 12 cabang & 4 region
│   ├── product_catalog.csv       # Katalog 4 produk deposit & 3 produk lending
│   ├── core_members.csv          # Data mentah anggota
│   ├── core_accounts.csv         # Data mentah rekening
│   ├── deposit_balances_monthly.csv
│   ├── loan_applications.csv
│   └── loan_balances_monthly.csv
├── config.py                     # Konfigurasi palet warna, tema, dan tata letak
├── dashboard.py                  # Titik masuk utama aplikasi Streamlit
├── data_load.py                  # Pipeline ETL in-memory (Python/Pandas) untuk dashboard
├── Query ETL dan OLAP.sql        # Skrip MySQL lengkap: Staging, ETL DW, Views, Validasi, & Kueri OLAP
├── logo.png                      # Aset logo Delta Community Credit Union
└── requirements.txt              # Daftar dependensi Python
```

---

## Cara Menjalankan Proyek

### 1. Menjalankan Dashboard Interaktif (Streamlit)

**Prasyarat:** Python 3.10+ (direkomendasikan Python 3.12).

1. Ekstrak arsip proyek dan masuk ke direktori utama:
   ```bash
   cd "Dashboard BIDW Delta Community"
   ```
2. Instal seluruh dependensi yang diperlukan:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run dashboard.py
   ```
4. Buka tautan lokal yang muncul di terminal (umumnya `http://localhost:8501`).

> **Catatan:** Pastikan variabel `raw_dir` di dalam `data_load.py` mengarah ke `"data"` agar *dashboard* memuat 7 file CSV asli di folder `data/`.

---

### 2. Menjalankan Skrip ETL & OLAP di MySQL

**Prasyarat:** MySQL 8.0+ (via MySQL Workbench, DBeaver, atau MySQL CLI).

1. Aktifkan izin pemuatan file lokal di MySQL:
   ```sql
   SET GLOBAL local_infile = 1;
   ```
   *(Pada MySQL Workbench: Edit Connection → tab **Advanced** → bagian **Others**, tambahkan `OPT_LOCAL_INFILE=1`.)*
2. Buka file `Query ETL dan OLAP.sql`.
3. Pada bagian **`LOAD DATA LOCAL INFILE`**, sesuaikan *path* `'data/<nama_file>.csv'` dengan *absolute path* folder `data/` di komputer Anda (gunakan garis miring `/`, misalnya `'C:/Users/Nama/Dashboard BIDW Delta Community/data/branch_master.csv'`).
4. Jalankan keseluruhan skrip untuk membangun database `dw_delta_community`, tabel *staging*, 5 tabel dimensi, 3 tabel fakta, 4 *view* presentasi, validasi jumlah baris, serta hasil kueri OLAP.

---

## Catatan Dataset

Seluruh data pada folder `data/` merupakan **dataset sintetik** yang dirancang khusus untuk simulasi akademik (mencakup 36 akhir bulan dari Januari 2023 hingga Desember 2025). Angka, tren, dan temuan pada *dashboard* maupun kueri SQL digunakan untuk mendemonstrasikan arsitektur *Data Warehouse* dan analisis *Business Intelligence*, bukan merepresentasikan data operasional atau keuangan aktual dari Delta Community Credit Union.