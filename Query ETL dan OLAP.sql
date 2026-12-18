-- MEMBUAT DATABASE
CREATE DATABASE IF NOT EXISTS dw_delta_community
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE dw_delta_community;

-- TAHAP 1: EXTRACT & STAGING LAYER (MEMUAT DATA MENTAH)

DROP TABLE IF EXISTS
    stg_branch_master,
    stg_product_catalog,
    stg_core_members,
    stg_core_accounts,
    stg_deposit_balances_monthly,
    stg_loan_applications,
    stg_loan_balances_monthly;

CREATE TABLE stg_branch_master (
    branch_code VARCHAR(10),
    branch_name VARCHAR(100),
    region      VARCHAR(50),
    city        VARCHAR(50),
    state       VARCHAR(10)
);

CREATE TABLE stg_product_catalog (
    product_code     VARCHAR(20),
    product_name     VARCHAR(100),
    product_family   VARCHAR(30),
    product_category VARCHAR(50)
);

CREATE TABLE stg_core_members (
    stg_row_id        BIGINT AUTO_INCREMENT PRIMARY KEY, -- Menjaga urutan asli baris (keep='first')
    member_id         VARCHAR(20),
    full_name         VARCHAR(150),
    national_id       VARCHAR(50),
    age_band          VARCHAR(20),
    branch_code       VARCHAR(10),
    member_since_date VARCHAR(30),
    close_date        VARCHAR(30),
    status            VARCHAR(30)
);

CREATE TABLE stg_core_accounts (
    account_id     VARCHAR(20),
    member_id      VARCHAR(20),
    product_code   VARCHAR(20),
    branch_code    VARCHAR(10),
    open_date      VARCHAR(30),
    close_date     VARCHAR(30),
    account_status VARCHAR(30)
);

CREATE TABLE stg_deposit_balances_monthly (
    month_end_date      VARCHAR(20),
    account_id          VARCHAR(20),
    member_id           VARCHAR(20),
    product_code        VARCHAR(20),
    branch_code         VARCHAR(10),
    deposit_balance_eom DECIMAL(18, 2),
    deposit_net_change  DECIMAL(18, 2)
);

CREATE TABLE stg_loan_applications (
    application_id     VARCHAR(20),
    account_id         VARCHAR(20),
    member_id          VARCHAR(20),
    product_code       VARCHAR(20),
    branch_code        VARCHAR(10),
    application_date   VARCHAR(30),
    approval_date      VARCHAR(30),
    funding_date       VARCHAR(30),
    requested_amount   DECIMAL(18, 2),
    days_to_fund       VARCHAR(20), -- Disimpan VARCHAR dulu karena memuat format desimal ('27.0') & kosong
    application_status VARCHAR(30)
);

CREATE TABLE stg_loan_balances_monthly (
    month_end_date         VARCHAR(20),
    account_id             VARCHAR(20),
    application_id         VARCHAR(20),
    member_id              VARCHAR(20),
    product_code           VARCHAR(20),
    branch_code            VARCHAR(10),
    loan_balance_eom       DECIMAL(18, 2),
    days_past_due          INT,
    delinquent_balance_eom DECIMAL(18, 2)
);

-- 1B. LOAD CSV KE TABEL STAGING

LOAD DATA LOCAL INFILE 'C:/Users/Lenovo/Documents/Dashboard BIDW Delta Community/data/branch_master.csv'
INTO TABLE stg_branch_master
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Lenovo/Documents/Dashboard BIDW Delta Community/data/product_catalog.csv'
INTO TABLE stg_product_catalog
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Lenovo/Documents/Dashboard BIDW Delta Community/data/core_members.csv'
INTO TABLE stg_core_members
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(member_id, full_name, national_id, age_band, branch_code, member_since_date, close_date, status);

LOAD DATA LOCAL INFILE 'C:/Users/Lenovo/Documents/Dashboard BIDW Delta Community/data/core_accounts.csv'
INTO TABLE stg_core_accounts
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Lenovo/Documents/Dashboard BIDW Delta Community/data/deposit_balances_monthly.csv'
INTO TABLE stg_deposit_balances_monthly
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Lenovo/Documents/Dashboard BIDW Delta Community/data/loan_applications.csv'
INTO TABLE stg_loan_applications
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

LOAD DATA LOCAL INFILE 'C:/Users/Lenovo/Documents/Dashboard BIDW Delta Community/data/loan_balances_monthly.csv'
INTO TABLE stg_loan_balances_monthly
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

-- TAHAP 2: TRANSFORM & LOAD - TABEL DIMENSI (CONFORMED DIMENSIONS)
-- Hapus tabel fakta terlebih dahulu sebelum dimensi agar tidak melanggar constraint FK
DROP TABLE IF EXISTS fact_membership, fact_deposit, fact_lending;
DROP TABLE IF EXISTS dim_account, dim_member, dim_product, dim_branch, dim_date;

-- 2A. dim_date (Rentang akhir bulan 2023-01-31 s.d. 2025-12-31)

CREATE TABLE dim_date (
    date_key       INT PRIMARY KEY,
    month_end_date DATE    NOT NULL UNIQUE,
    year           INT     NOT NULL,
    month_label    CHAR(7) NOT NULL
);

INSERT INTO dim_date (date_key, month_end_date, year, month_label)
WITH RECURSIVE date_seq AS (
    SELECT DATE('2023-01-31') AS month_end_date
    UNION ALL
    SELECT LAST_DAY(DATE_ADD(month_end_date, INTERVAL 1 DAY))
    FROM date_seq
    WHERE month_end_date < DATE('2025-12-31')
)
SELECT
    CAST(DATE_FORMAT(month_end_date, '%Y%m%d') AS UNSIGNED) AS date_key,
    month_end_date,
    YEAR(month_end_date)                                    AS year,
    DATE_FORMAT(month_end_date, '%Y-%m')                    AS month_label
FROM date_seq;

-- 2B. dim_branch & dim_product

CREATE TABLE dim_branch (
    branch_code VARCHAR(10) PRIMARY KEY,
    branch_name VARCHAR(100),
    region      VARCHAR(50),
    city        VARCHAR(50),
    state       VARCHAR(10)
);

INSERT INTO dim_branch (branch_code, branch_name, region, city, state)
SELECT DISTINCT
    TRIM(branch_code),
    TRIM(branch_name),
    TRIM(region),
    TRIM(city),
    TRIM(state)
FROM stg_branch_master;

CREATE TABLE dim_product (
    product_code     VARCHAR(20) PRIMARY KEY,
    product_name     VARCHAR(100),
    product_family   VARCHAR(30),
    product_category VARCHAR(50)
);

INSERT INTO dim_product (product_code, product_name, product_family, product_category)
SELECT DISTINCT
    TRIM(product_code),
    TRIM(product_name),
    TRIM(product_family),
    TRIM(product_category)
FROM stg_product_catalog;

-- 2C. dim_member (Cleaning tanggal, standardisasi status, deduplikasi, & PII)
-- Aturan pembersihan:
--   1. Menyeragamkan format member_since_date ('YYYY-MM-DD' dan 'DD/MM/YYYY').
--   2. Menyeragamkan status menjadi Title Case ('Active', 'Closed').
--   3. Menghapus baris duplikat member_id (keep='first') dan branch_code kosong.
--   4. Melakukan tokenisasi PII (full_name & national_id) dengan SHA-256
--      (prefix 'TKN-' + 16 karakter hex huruf besar) dan membuang kolom aslinya.

CREATE TABLE dim_member (
    member_id         VARCHAR(20) PRIMARY KEY,
    age_band          VARCHAR(20),
    branch_code       VARCHAR(10) NOT NULL,
    member_since_date DATE,
    close_date        DATE,
    status            VARCHAR(20),
    full_name_token   VARCHAR(25),
    national_id_token VARCHAR(25),
    INDEX idx_dim_member_branch (branch_code)
);

INSERT INTO dim_member (
    member_id, age_band, branch_code, member_since_date,
    close_date, status, full_name_token, national_id_token
)
WITH ranked_members AS (
    SELECT
        TRIM(member_id)   AS member_id,
        TRIM(full_name)   AS full_name,
        TRIM(national_id) AS national_id,
        TRIM(age_band)    AS age_band,
        NULLIF(TRIM(branch_code), '') AS branch_code,
        CASE
            WHEN TRIM(member_since_date) LIKE '%/%'
                THEN STR_TO_DATE(TRIM(member_since_date), '%d/%m/%Y')
            ELSE STR_TO_DATE(NULLIF(TRIM(member_since_date), ''), '%Y-%m-%d')
        END AS member_since_date,
        STR_TO_DATE(NULLIF(TRIM(close_date), ''), '%Y-%m-%d') AS close_date,
        CONCAT(
            UPPER(LEFT(TRIM(status), 1)),
            LOWER(SUBSTRING(TRIM(status), 2))
        ) AS status,
        ROW_NUMBER() OVER (PARTITION BY TRIM(member_id) ORDER BY stg_row_id) AS rn
    FROM stg_core_members
)
SELECT
    member_id,
    age_band,
    branch_code,
    member_since_date,
    close_date,
    status,
    CASE
        WHEN NULLIF(full_name, '') IS NULL THEN NULL
        ELSE CONCAT('TKN-', UPPER(LEFT(SHA2(full_name, 256), 16)))
    END AS full_name_token,
    CASE
        WHEN NULLIF(national_id, '') IS NULL THEN NULL
        ELSE CONCAT('TKN-', UPPER(LEFT(SHA2(national_id, 256), 16)))
    END AS national_id_token
FROM ranked_members
WHERE rn = 1
  AND branch_code IS NOT NULL;

-- 2D. dim_account (Menyatukan rekening Deposit, Loan, & Loan Application)
-- Aturan pembentukan:
--   1. Rekening Deposit diambil dari stg_core_accounts khusus product_family='Deposit'
--      yang member_id-nya valid di dim_member ATAU account_id-nya masih memiliki
--      saldo valid (>= 0) di stg_deposit_balances_monthly.
--   2. Rekening Loan & Loan Application diambil dari stg_loan_applications
--      untuk member_id yang valid di dim_member:
--      - Status 'Funded' -> account_type = 'Loan', open_date = funding_date.
--      - Selain 'Funded' -> account_type = 'Loan Application', open_date = NULL.
--   3. Digabung (UNION ALL), diurutkan (NULL di posisi akhir), lalu diberi
--      surrogate key account_key berurutan mulai dari 1.

CREATE TABLE dim_account (
    account_key      INT PRIMARY KEY,
    account_id       VARCHAR(20),
    application_id   VARCHAR(20),
    account_type     VARCHAR(20) NOT NULL,
    account_status   VARCHAR(30),
    open_date        DATE,
    close_date       DATE,
    application_date DATE,
    approval_date    DATE,
    funding_date     DATE,
    INDEX idx_dim_acc_dep (account_type, account_id),
    INDEX idx_dim_acc_lnd (account_type, application_id)
);

INSERT INTO dim_account (
    account_key, account_id, application_id, account_type, account_status,
    open_date, close_date, application_date, approval_date, funding_date
)
WITH valid_dep_accounts AS (
    SELECT DISTINCT TRIM(d.account_id) AS account_id
    FROM stg_deposit_balances_monthly d
    INNER JOIN dim_member m ON TRIM(d.member_id) = m.member_id
    WHERE d.deposit_balance_eom >= 0
),
deposit_accounts AS (
    SELECT
        CONVERT(TRIM(a.account_id) USING utf8mb4)
            COLLATE utf8mb4_unicode_ci AS account_id,

        CAST(NULL AS CHAR(20) CHARACTER SET utf8mb4)
            COLLATE utf8mb4_unicode_ci AS application_id,

        _utf8mb4'Deposit' COLLATE utf8mb4_unicode_ci AS account_type,

        CONVERT(TRIM(a.account_status) USING utf8mb4)
            COLLATE utf8mb4_unicode_ci AS account_status,

        STR_TO_DATE(NULLIF(TRIM(a.open_date), ''), '%Y-%m-%d') AS open_date,
        STR_TO_DATE(NULLIF(TRIM(a.close_date), ''), '%Y-%m-%d') AS close_date,
        CAST(NULL AS DATE) AS application_date,
        CAST(NULL AS DATE) AS approval_date,
        CAST(NULL AS DATE) AS funding_date

    FROM stg_core_accounts a
    INNER JOIN dim_product p
        ON TRIM(a.product_code) = p.product_code
       AND p.product_family = 'Deposit'

    WHERE TRIM(a.member_id) IN (SELECT member_id FROM dim_member)
       OR TRIM(a.account_id) IN (SELECT account_id FROM valid_dep_accounts)
),
lending_accounts AS (
    SELECT
        CONVERT(NULLIF(TRIM(l.account_id), '') USING utf8mb4)
            COLLATE utf8mb4_unicode_ci AS account_id,

        CONVERT(TRIM(l.application_id) USING utf8mb4)
            COLLATE utf8mb4_unicode_ci AS application_id,

        CASE
            WHEN TRIM(l.application_status) = 'Funded'
                THEN _utf8mb4'Loan'
            ELSE _utf8mb4'Loan Application'
        END COLLATE utf8mb4_unicode_ci AS account_type,

        CONVERT(TRIM(l.application_status) USING utf8mb4)
            COLLATE utf8mb4_unicode_ci AS account_status,

        CASE
            WHEN TRIM(l.application_status) = 'Funded'
                THEN STR_TO_DATE(NULLIF(TRIM(l.funding_date), ''), '%Y-%m-%d')
            ELSE NULL
        END AS open_date,

        CAST(NULL AS DATE) AS close_date,

        STR_TO_DATE(NULLIF(TRIM(l.application_date), ''), '%Y-%m-%d') AS application_date,
        STR_TO_DATE(NULLIF(TRIM(l.approval_date), ''), '%Y-%m-%d') AS approval_date,
        STR_TO_DATE(NULLIF(TRIM(l.funding_date), ''), '%Y-%m-%d') AS funding_date

    FROM stg_loan_applications l
    INNER JOIN dim_member m ON TRIM(l.member_id) = m.member_id
),
combined_accounts AS (
    SELECT * FROM deposit_accounts
    UNION ALL
    SELECT * FROM lending_accounts
)
SELECT
    ROW_NUMBER() OVER (
        ORDER BY
            account_type,
            (account_id IS NULL), account_id,
            (application_id IS NULL), application_id
    ) AS account_key,
    account_id,
    application_id,
    account_type,
    account_status,
    open_date,
    close_date,
    application_date,
    approval_date,
    funding_date
FROM combined_accounts;

-- TAHAP 3: TRANSFORM & LOAD - TABEL FAKTA (FACT CONSTELLATION)
-- 3A. fact_deposit (Grain: snapshot bulanan per rekening simpanan)

CREATE TABLE fact_deposit (
    date_key            INT            NOT NULL,
    month_end_date      DATE           NOT NULL,
    account_key         INT,
    account_id          VARCHAR(20)    NOT NULL,
    member_id           VARCHAR(20)    NOT NULL,
    product_code        VARCHAR(20)    NOT NULL,
    branch_code         VARCHAR(10)    NOT NULL,
    deposit_balance_eom DECIMAL(18, 2) NOT NULL,
    deposit_net_change  DECIMAL(18, 2) NOT NULL,
    INDEX idx_fdep_date_mem (date_key, member_id),
    INDEX idx_fdep_branch   (branch_code),
    INDEX idx_fdep_product  (product_code),
    INDEX idx_fdep_account  (account_key),
    FOREIGN KEY (date_key)     REFERENCES dim_date(date_key),
    FOREIGN KEY (branch_code)  REFERENCES dim_branch(branch_code),
    FOREIGN KEY (product_code) REFERENCES dim_product(product_code),
    FOREIGN KEY (member_id)    REFERENCES dim_member(member_id),
    FOREIGN KEY (account_key)  REFERENCES dim_account(account_key)
);

INSERT INTO fact_deposit (
    date_key, month_end_date, account_key, account_id, member_id,
    product_code, branch_code, deposit_balance_eom, deposit_net_change
)
SELECT
    d.date_key,
    d.month_end_date,
    acc.account_key,
    TRIM(s.account_id)   AS account_id,
    m.member_id,
    TRIM(s.product_code) AS product_code,
    TRIM(s.branch_code)  AS branch_code,
    s.deposit_balance_eom,
    s.deposit_net_change
FROM stg_deposit_balances_monthly s
INNER JOIN dim_member m
    ON TRIM(s.member_id) = m.member_id
INNER JOIN dim_date d
    ON STR_TO_DATE(TRIM(s.month_end_date), '%Y-%m-%d') = d.month_end_date
LEFT JOIN dim_account acc
    ON TRIM(s.account_id) = acc.account_id
   AND acc.account_type = 'Deposit'
WHERE s.deposit_balance_eom >= 0;

-- 3B. fact_lending (Grain: bulanan per application_id, member, produk, cabang)
CREATE TABLE fact_lending (
    date_key               INT            NOT NULL,
    month_end_date         DATE           NOT NULL,
    account_key            INT,
    application_id         VARCHAR(20)    NOT NULL,
    member_id              VARCHAR(20)    NOT NULL,
    product_code           VARCHAR(20)    NOT NULL,
    branch_code            VARCHAR(10)    NOT NULL,
    loan_balance_eom       DECIMAL(18, 2) NOT NULL DEFAULT 0.00,
    delinquent_balance_eom DECIMAL(18, 2) NOT NULL DEFAULT 0.00,
    applications_received  INT            NOT NULL DEFAULT 0,
    applications_approved  INT            NOT NULL DEFAULT 0,
    loans_funded_count     INT            NOT NULL DEFAULT 0,
    days_to_fund_total     INT            NOT NULL DEFAULT 0,
    INDEX idx_flnd_date_mem (date_key, member_id),
    INDEX idx_flnd_branch   (branch_code),
    INDEX idx_flnd_product  (product_code),
    INDEX idx_flnd_account  (account_key),
    FOREIGN KEY (date_key)     REFERENCES dim_date(date_key),
    FOREIGN KEY (branch_code)  REFERENCES dim_branch(branch_code),
    FOREIGN KEY (product_code) REFERENCES dim_product(product_code),
    FOREIGN KEY (member_id)    REFERENCES dim_member(member_id),
    FOREIGN KEY (account_key)  REFERENCES dim_account(account_key)
);

INSERT INTO fact_lending (
    date_key, month_end_date, account_key, application_id, member_id,
    product_code, branch_code, loan_balance_eom, delinquent_balance_eom,
    applications_received, applications_approved, loans_funded_count, days_to_fund_total
)
WITH apps_clean AS (
    SELECT
        TRIM(a.application_id) AS application_id,
        m.member_id,
        TRIM(a.product_code)   AS product_code,
        TRIM(a.branch_code)    AS branch_code,
        LAST_DAY(STR_TO_DATE(NULLIF(TRIM(a.application_date), ''), '%Y-%m-%d')) AS app_me,
        LAST_DAY(STR_TO_DATE(NULLIF(TRIM(a.approval_date), ''), '%Y-%m-%d'))    AS appr_me,
        LAST_DAY(STR_TO_DATE(NULLIF(TRIM(a.funding_date), ''), '%Y-%m-%d'))     AS fund_me,
        ROUND(CAST(NULLIF(TRIM(a.days_to_fund), '') AS DECIMAL(10, 2)))         AS days_to_fund
    FROM stg_loan_applications a
    INNER JOIN dim_member m ON TRIM(a.member_id) = m.member_id
),
rec AS (
    SELECT
        app_me AS month_end_date, application_id, member_id, product_code, branch_code,
        COUNT(*) AS applications_received
    FROM apps_clean
    WHERE app_me IS NOT NULL
    GROUP BY app_me, application_id, member_id, product_code, branch_code
),
appr AS (
    SELECT
        appr_me AS month_end_date, application_id, member_id, product_code, branch_code,
        COUNT(*) AS applications_approved
    FROM apps_clean
    WHERE appr_me IS NOT NULL
    GROUP BY appr_me, application_id, member_id, product_code, branch_code
),
fund AS (
    SELECT
        fund_me AS month_end_date, application_id, member_id, product_code, branch_code,
        COUNT(application_id)          AS loans_funded_count,
        COALESCE(SUM(days_to_fund), 0) AS days_to_fund_total
    FROM apps_clean
    WHERE fund_me IS NOT NULL
    GROUP BY fund_me, application_id, member_id, product_code, branch_code
),
lbal AS (
    SELECT
        STR_TO_DATE(TRIM(b.month_end_date), '%Y-%m-%d') AS month_end_date,
        TRIM(b.application_id)                          AS application_id,
        m.member_id,
        TRIM(b.product_code)                            AS product_code,
        TRIM(b.branch_code)                             AS branch_code,
        SUM(b.loan_balance_eom)                         AS loan_balance_eom,
        SUM(b.delinquent_balance_eom)                   AS delinquent_balance_eom
    FROM stg_loan_balances_monthly b
    INNER JOIN dim_member m ON TRIM(b.member_id) = m.member_id
    GROUP BY 1, 2, 3, 4, 5
),
key_spine AS (
    SELECT month_end_date, application_id, member_id, product_code, branch_code FROM lbal
    UNION
    SELECT month_end_date, application_id, member_id, product_code, branch_code FROM rec
    UNION
    SELECT month_end_date, application_id, member_id, product_code, branch_code FROM appr
    UNION
    SELECT month_end_date, application_id, member_id, product_code, branch_code FROM fund
)
SELECT
    d.date_key,
    d.month_end_date,
    acc.account_key,
    k.application_id,
    k.member_id,
    k.product_code,
    k.branch_code,
    COALESCE(lb.loan_balance_eom, 0.00)       AS loan_balance_eom,
    COALESCE(lb.delinquent_balance_eom, 0.00) AS delinquent_balance_eom,
    COALESCE(r.applications_received, 0)      AS applications_received,
    COALESCE(ap.applications_approved, 0)     AS applications_approved,
    COALESCE(f.loans_funded_count, 0)         AS loans_funded_count,
    COALESCE(f.days_to_fund_total, 0)         AS days_to_fund_total
FROM key_spine k
INNER JOIN dim_date d
    ON k.month_end_date = d.month_end_date
LEFT JOIN lbal lb
    ON k.month_end_date = lb.month_end_date
   AND k.application_id = lb.application_id
   AND k.member_id      = lb.member_id
   AND k.product_code   = lb.product_code
   AND k.branch_code    = lb.branch_code
LEFT JOIN rec r
    ON k.month_end_date = r.month_end_date
   AND k.application_id = r.application_id
   AND k.member_id      = r.member_id
   AND k.product_code   = r.product_code
   AND k.branch_code    = r.branch_code
LEFT JOIN appr ap
    ON k.month_end_date = ap.month_end_date
   AND k.application_id = ap.application_id
   AND k.member_id      = ap.member_id
   AND k.product_code   = ap.product_code
   AND k.branch_code    = ap.branch_code
LEFT JOIN fund f
    ON k.month_end_date = f.month_end_date
   AND k.application_id = f.application_id
   AND k.member_id      = f.member_id
   AND k.product_code   = f.product_code
   AND k.branch_code    = f.branch_code
LEFT JOIN dim_account acc
    ON k.application_id = acc.application_id
   AND acc.account_type <> 'Deposit';

-- 3C. fact_membership (Grain: snapshot bulanan per member_id)

CREATE TABLE fact_membership (
    date_key             INT         NOT NULL,
    month_end_date       DATE        NOT NULL,
    member_id            VARCHAR(20) NOT NULL,
    branch_code          VARCHAR(10) NOT NULL,
    new_member_count     TINYINT     NOT NULL,
    closed_member_count  TINYINT     NOT NULL,
    dep_cnt              INT         NOT NULL DEFAULT 0,
    lnd_cnt              INT         NOT NULL DEFAULT 0,
    active_account_count INT         NOT NULL DEFAULT 0,
    active_member_count  TINYINT     NOT NULL DEFAULT 0,
    PRIMARY KEY (date_key, member_id),
    INDEX idx_fmem_branch (branch_code),
    FOREIGN KEY (date_key)    REFERENCES dim_date(date_key),
    FOREIGN KEY (branch_code) REFERENCES dim_branch(branch_code),
    FOREIGN KEY (member_id)   REFERENCES dim_member(member_id)
);

INSERT INTO fact_membership (
    date_key, month_end_date, member_id, branch_code,
    new_member_count, closed_member_count,
    dep_cnt, lnd_cnt, active_account_count, active_member_count
)
WITH dep_cnt AS (
    SELECT date_key, member_id, COUNT(*) AS dep_cnt
    FROM fact_deposit
    GROUP BY date_key, member_id
),
lnd_cnt AS (
    SELECT
        CAST(DATE_FORMAT(STR_TO_DATE(TRIM(b.month_end_date), '%Y-%m-%d'), '%Y%m%d') AS UNSIGNED) AS date_key,
        m.member_id,
        COUNT(*) AS lnd_cnt
    FROM stg_loan_balances_monthly b
    INNER JOIN dim_member m ON TRIM(b.member_id) = m.member_id
    WHERE b.loan_balance_eom > 0
    GROUP BY 1, 2
),
member_snapshot AS (
    SELECT
        d.date_key,
        d.month_end_date,
        m.member_id,
        m.branch_code,
        CASE
            WHEN m.member_since_date BETWEEN DATE_FORMAT(d.month_end_date, '%Y-%m-01') AND d.month_end_date
                THEN 1 ELSE 0
        END AS new_member_count,
        CASE
            WHEN m.close_date BETWEEN DATE_FORMAT(d.month_end_date, '%Y-%m-01') AND d.month_end_date
                THEN 1 ELSE 0
        END AS closed_member_count,
        COALESCE(dc.dep_cnt, 0) AS dep_cnt,
        COALESCE(lc.lnd_cnt, 0) AS lnd_cnt
    FROM dim_date d
    INNER JOIN dim_member m
        ON m.member_since_date <= d.month_end_date
    LEFT JOIN dep_cnt dc
        ON d.date_key = dc.date_key AND m.member_id = dc.member_id
    LEFT JOIN lnd_cnt lc
        ON d.date_key = lc.date_key AND m.member_id = lc.member_id
)
SELECT
    date_key,
    month_end_date,
    member_id,
    branch_code,
    new_member_count,
    closed_member_count,
    dep_cnt,
    lnd_cnt,
    (dep_cnt + lnd_cnt) AS active_account_count,
    CASE WHEN (dep_cnt + lnd_cnt) >= 1 THEN 1 ELSE 0 END AS active_member_count
FROM member_snapshot;

-- TAHAP 4: PRESENTATION LAYER (VIEWS UNTUK DASHBOARD & CROSS-SUBJECT KPI)

CREATE OR REPLACE VIEW vw_dashboard_membership AS
SELECT
    f.date_key, f.month_end_date, d.year, d.month_label,
    f.member_id, m.age_band,
    f.branch_code, b.branch_name, b.region,
    f.new_member_count, f.closed_member_count,
    f.dep_cnt, f.lnd_cnt, f.active_account_count, f.active_member_count
FROM fact_membership f
LEFT JOIN dim_date d   ON f.date_key    = d.date_key
LEFT JOIN dim_branch b ON f.branch_code = b.branch_code
LEFT JOIN dim_member m ON f.member_id   = m.member_id;

CREATE OR REPLACE VIEW vw_dashboard_deposit AS
SELECT
    f.date_key, f.month_end_date, d.year, d.month_label,
    f.account_key, f.account_id, acc.account_status, acc.open_date, acc.close_date,
    f.member_id, m.age_band,
    f.branch_code, b.branch_name, b.region,
    f.product_code, p.product_name, p.product_family, p.product_category,
    f.deposit_balance_eom, f.deposit_net_change
FROM fact_deposit f
LEFT JOIN dim_date d      ON f.date_key     = d.date_key
LEFT JOIN dim_branch b    ON f.branch_code  = b.branch_code
LEFT JOIN dim_product p   ON f.product_code = p.product_code
LEFT JOIN dim_member m    ON f.member_id    = m.member_id
LEFT JOIN dim_account acc ON f.account_key  = acc.account_key;

CREATE OR REPLACE VIEW vw_dashboard_lending AS
SELECT
    f.date_key, f.month_end_date, d.year, d.month_label,
    f.account_key, f.application_id, acc.account_id, acc.account_type, acc.account_status,
    acc.application_date, acc.approval_date, acc.funding_date,
    f.member_id, m.age_band,
    f.branch_code, b.branch_name, b.region,
    f.product_code, p.product_name, p.product_family, p.product_category,
    f.loan_balance_eom, f.delinquent_balance_eom,
    f.applications_received, f.applications_approved,
    f.loans_funded_count, f.days_to_fund_total
FROM fact_lending f
LEFT JOIN dim_date d      ON f.date_key     = d.date_key
LEFT JOIN dim_branch b    ON f.branch_code  = b.branch_code
LEFT JOIN dim_product p   ON f.product_code = p.product_code
LEFT JOIN dim_member m    ON f.member_id    = m.member_id
LEFT JOIN dim_account acc ON f.account_key  = acc.account_key;

CREATE OR REPLACE VIEW vw_kpi_cross_subject_monthly AS
SELECT
    d.date_key,
    d.month_end_date,
    d.year,
    d.month_label,
    COALESCE(mem.active_members, 0)         AS active_members,
    COALESCE(mem.both_products_members, 0)  AS both_products_members,
    COALESCE(dep.total_deposit_eom, 0.00)   AS total_deposit_eom,
    COALESCE(lnd.total_loan_eom, 0.00)      AS total_loan_eom,
    ROUND(
        COALESCE(dep.total_deposit_eom, 0.00) / NULLIF(mem.active_members, 0),
        2
    ) AS avg_balance_per_member,
    ROUND(
        (COALESCE(lnd.total_loan_eom, 0.00) / NULLIF(dep.total_deposit_eom, 0.00)) * 100,
        2
    ) AS loan_to_deposit_ratio_pct,
    ROUND(
        (COALESCE(mem.both_products_members, 0) / NULLIF(mem.active_members, 0)) * 100,
        2
    ) AS share_both_products_pct
FROM dim_date d
LEFT JOIN (
    SELECT
        date_key,
        SUM(active_member_count) AS active_members,
        SUM(CASE WHEN dep_cnt >= 1 AND lnd_cnt >= 1 THEN 1 ELSE 0 END) AS both_products_members
    FROM fact_membership
    GROUP BY date_key
) mem ON d.date_key = mem.date_key
LEFT JOIN (
    SELECT date_key, SUM(deposit_balance_eom) AS total_deposit_eom
    FROM fact_deposit
    GROUP BY date_key
) dep ON d.date_key = dep.date_key
LEFT JOIN (
    SELECT date_key, SUM(loan_balance_eom) AS total_loan_eom
    FROM fact_lending
    GROUP BY date_key
) lnd ON d.date_key = lnd.date_key
ORDER BY d.date_key;

-- TAHAP 5: VALIDASI DATA (DATA QUALITY & ROW COUNT CHECK)

SELECT 'dim_date'        AS table_name, COUNT(*) AS row_count FROM dim_date
UNION ALL SELECT 'dim_branch',      COUNT(*) FROM dim_branch
UNION ALL SELECT 'dim_product',     COUNT(*) FROM dim_product
UNION ALL SELECT 'dim_member',      COUNT(*) FROM dim_member
UNION ALL SELECT 'dim_account',     COUNT(*) FROM dim_account
UNION ALL SELECT 'fact_membership', COUNT(*) FROM fact_membership
UNION ALL SELECT 'fact_deposit',    COUNT(*) FROM fact_deposit
UNION ALL SELECT 'fact_lending',    COUNT(*) FROM fact_lending;

-- Roll-up
SELECT
    COALESCE(CAST(year AS CHAR), 'TOTAL')       AS tahun,
    ROUND(SUM(deposit_net_change) / 1000000, 2) AS net_deposit_growth_M
FROM vw_dashboard_deposit
GROUP BY year WITH ROLLUP;

-- Ringkasan per Region
SELECT
    region,
    SUM(loans_funded_count) AS funded_loans,
    ROUND(SUM(days_to_fund_total) / NULLIF(SUM(loans_funded_count), 0), 2) AS avg_days_to_fund
FROM vw_dashboard_lending
GROUP BY region
ORDER BY avg_days_to_fund DESC;

-- Drill-down ke cabang di Region East Metro
SELECT
    branch_code,
    branch_name,
    SUM(loans_funded_count) AS funded_loans,
    ROUND(SUM(days_to_fund_total) / NULLIF(SUM(loans_funded_count), 0), 2) AS avg_days_to_fund
FROM vw_dashboard_lending
WHERE region = 'East Metro'
GROUP BY branch_code, branch_name
HAVING SUM(loans_funded_count) > 0
ORDER BY avg_days_to_fund DESC;

-- Slicing
SELECT
    product_name,
    ROUND(SUM(deposit_net_change) / 1000000, 2) AS net_growth_2025_M
FROM vw_dashboard_deposit
WHERE year = 2025
GROUP BY product_name
ORDER BY net_growth_2025_M DESC;

-- Dicing
SELECT
    branch_name,
    age_band,
    COUNT(*)                                     AS jumlah_rekening,
    ROUND(SUM(deposit_balance_eom) / 1000000, 2) AS deposit_balance_M
FROM vw_dashboard_deposit
WHERE month_label = '2025-12'
  AND region = 'East Metro'
  AND age_band IN ('18-25', '26-35')
  AND product_category = 'High-Yield'
GROUP BY branch_name, age_band
ORDER BY branch_name, age_band;

-- Pivot Table
SELECT
    COALESCE(region, 'TOTAL') AS region,
    ROUND(SUM(CASE WHEN product_name = 'Basic Checking'  THEN deposit_balance_eom ELSE 0 END) / 1000000, 2) AS basic_checking_M,
    ROUND(SUM(CASE WHEN product_name = 'Premier Savings' THEN deposit_balance_eom ELSE 0 END) / 1000000, 2) AS premier_savings_M,
    ROUND(SUM(CASE WHEN product_name = 'Money Market'    THEN deposit_balance_eom ELSE 0 END) / 1000000, 2) AS money_market_M,
    ROUND(SUM(CASE WHEN product_name = 'Certificate'     THEN deposit_balance_eom ELSE 0 END) / 1000000, 2) AS certificate_M,
    ROUND(SUM(deposit_balance_eom) / 1000000, 2) AS total_M
FROM vw_dashboard_deposit
WHERE month_label = '2025-12'
GROUP BY region WITH ROLLUP;