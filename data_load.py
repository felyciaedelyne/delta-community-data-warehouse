import os
import hashlib
from datetime import timedelta
import numpy as np
import pandas as pd
import streamlit as st

#Menyamarkan informasi pribadi
def tokenize_pii(val):
    return None if pd.isna(val) else "TKN-" + hashlib.sha256(str(val).encode()).hexdigest()[:16].upper()

#Memuat data
@st.cache_data(show_spinner="Memuat data Delta Community CU...")
def load_dw():
    rng = np.random.default_rng(42)
    try:
        month_ends = pd.date_range("2023-01-31", "2025-12-31", freq="ME")
    except ValueError:
        month_ends = pd.date_range("2023-01-31", "2025-12-31", freq="M")

    #Memeriksa raw data
    raw_dir = "data/raw"
    files = [
        "branch_master.csv", "product_catalog.csv", "core_members.csv",
        "core_accounts.csv", "deposit_balances_monthly.csv",
        "loan_applications.csv", "loan_balances_monthly.csv",
    ]
    if all(os.path.exists(os.path.join(raw_dir, f)) for f in files):
        df_branch = pd.read_csv(f"{raw_dir}/branch_master.csv")
        df_product = pd.read_csv(f"{raw_dir}/product_catalog.csv")
        df_members = pd.read_csv(f"{raw_dir}/core_members.csv")
        df_accounts = pd.read_csv(f"{raw_dir}/core_accounts.csv")
        df_dep_bal = pd.read_csv(f"{raw_dir}/deposit_balances_monthly.csv")
        df_loan_apps = pd.read_csv(f"{raw_dir}/loan_applications.csv")
        df_loan_bal = pd.read_csv(f"{raw_dir}/loan_balances_monthly.csv")
    else:
        branches_data = [
            ("BR01", "Atlanta Midtown", "Central Metro", "Atlanta", "GA"),
            ("BR02", "Buckhead", "Central Metro", "Atlanta", "GA"),
            ("BR03", "Downtown Peachtree", "Central Metro", "Atlanta", "GA"),
            ("BR04", "Alpharetta", "North Metro", "Alpharetta", "GA"),
            ("BR05", "Marietta", "North Metro", "Marietta", "GA"),
            ("BR06", "Roswell", "North Metro", "Roswell", "GA"),
            ("BR07", "Peachtree City", "South Metro", "Peachtree City", "GA"),
            ("BR08", "Newnan", "South Metro", "Newnan", "GA"),
            ("BR09", "Fayetteville", "South Metro", "Fayetteville", "GA"),
            ("BR10", "Decatur", "East Metro", "Decatur", "GA"),
            ("BR11", "Snellville", "East Metro", "Snellville", "GA"),
            ("BR12", "Conyers", "East Metro", "Conyers", "GA"),
        ]
        df_branch = pd.DataFrame(branches_data, columns=["branch_code", "branch_name", "region", "city", "state"])
        products_data = [
            ("PRD_DEP_01", "Basic Checking", "Deposit", "Transactional"),
            ("PRD_DEP_02", "Premier Savings", "Deposit", "Savings"),
            ("PRD_DEP_03", "Money Market", "Deposit", "High-Yield"),
            ("PRD_DEP_04", "Certificate", "Deposit", "Term Deposit"),
            ("PRD_LND_01", "Business Term Loan", "Lending", "Term Financing"),
            ("PRD_LND_02", "Business Line of Credit", "Lending", "Revolving Credit"),
            ("PRD_LND_03", "Commercial Real Estate Loan", "Lending", "Real Estate"),
        ]
        df_product = pd.DataFrame(products_data, columns=["product_code", "product_name", "product_family", "product_category"])

        age_bands = ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
        age_probs = [0.14, 0.22, 0.23, 0.19, 0.13, 0.09]
        b_codes = df_branch["branch_code"].tolist()
        members, m_c = [], 1

        #Membuat data anggota
        def make_m(mid, jdt):
            ab = rng.choice(age_bands, p=age_probs)
            bc = rng.choice(b_codes)
            cp = 0.07 + (0.16 if ab == "18-25" else 0.0) + (0.12 if bc in ("BR03", "BR07") else 0.0)
            cdt, st_m = None, "Active"
            if rng.random() < cp:
                s_c = max(jdt + timedelta(days=45), pd.Timestamp("2023-01-15"))
                md = (pd.Timestamp("2025-12-31") - s_c).days
                if md > 10:
                    cdt = (s_c + timedelta(days=int(rng.integers(0, md)))).strftime("%Y-%m-%d")
                    st_m = "Closed"
            return {
                "member_id": f"MEM{mid:06d}",
                "full_name": f"SYN-Member-{mid:06d}",
                "national_id": f"SYN-ID-{mid:08d}",
                "age_band": ab,
                "branch_code": bc,
                "member_since_date": jdt.strftime("%Y-%m-%d"),
                "close_date": cdt,
                "status": st_m,
            }

        for _ in range(3000):
            members.append(make_m(m_c, pd.Timestamp("2018-01-01") + timedelta(days=int(rng.integers(0, 1825)))))
            m_c += 1
        for me in month_ends:
            ms = me.replace(day=1)
            for _ in range(int(rng.integers(60, 111))):
                members.append(make_m(m_c, ms + timedelta(days=int(rng.integers(0, (me - ms).days + 1)))))
                m_c += 1
        df_members = pd.DataFrame(members)

        #Membuat data deposito 
        dep_bal, acc_c = [], 1
        acc_rows = []
        dep_p = ["PRD_DEP_01", "PRD_DEP_02", "PRD_DEP_03", "PRD_DEP_04"]
        ranges = {"PRD_DEP_01": (1500, 7500), "PRD_DEP_02": (5000, 22000), "PRD_DEP_03": (15000, 55000), "PRD_DEP_04": (10000, 45000)}
        for r in df_members.itertuples(index=False):
            n_dep = int(rng.choice([1, 2, 3, 4], p=[0.35, 0.38, 0.19, 0.08]))
            mj = pd.Timestamp(r.member_since_date)
            mc = pd.Timestamp(r.close_date) if pd.notna(r.close_date) else None
            for pc in rng.choice(dep_p, size=n_dep, replace=False):
                aid = f"ACC{acc_c:07d}"
                acc_c += 1
                od = mj + timedelta(days=int(rng.integers(0, 10)))
                acc_rows.append({
                    "account_id": aid,
                    "member_id": r.member_id,
                    "product_code": pc,
                    "branch_code": r.branch_code,
                    "open_date": od.strftime("%Y-%m-%d"),
                    "close_date": mc.strftime("%Y-%m-%d") if mc is not None else None,
                    "account_status": "Closed" if mc is not None else "Active",
                })
                bal = float(rng.uniform(*ranges[pc]))
                for me in month_ends:
                    if od <= me and (mc is None or mc > me):
                        g = rng.normal(0.024, 0.02) if pc == "PRD_DEP_03" else rng.normal(0.005, 0.018)
                        prev = bal
                        bal = max(100.0, bal * (1.0 + g))
                        dep_bal.append({
                            "month_end_date": me.strftime("%Y-%m-%d"),
                            "account_id": aid,
                            "member_id": r.member_id,
                            "product_code": pc,
                            "branch_code": r.branch_code,
                            "deposit_balance_eom": round(bal, 2),
                            "deposit_net_change": round(bal - prev, 2),
                        })

        #Membuat data pinjaman
        l_apps, l_bal, app_c = [], [], 1
        lnd_p = ["PRD_LND_01", "PRD_LND_02", "PRD_LND_03"]
        elig = df_members.sample(frac=0.14, random_state=42).to_dict("records")
        for me in month_ends:
            ms = me.replace(day=1)
            for _ in range(int(rng.integers(20, 61))):
                m = elig[int(rng.integers(0, len(elig)))]
                if pd.Timestamp(m["member_since_date"]) > me or (pd.notna(m["close_date"]) and pd.Timestamp(m["close_date"]) <= me):
                    continue
                aid_app = f"APP{app_c:06d}"
                acc_id = f"LN{app_c:06d}"
                app_c += 1
                pc = rng.choice(lnd_p, p=[0.45, 0.35, 0.20])
                bc = m["branch_code"]
                adt = ms + timedelta(days=int(rng.integers(0, (me - ms).days + 1)))
                is_appr = rng.random() < (0.65 + (0.06 if pc == "PRD_LND_01" else -0.06 if pc == "PRD_LND_03" else 0.0))
                apdt, fdt, dtf, sta = None, None, None, "Rejected"
                amt = round(float(rng.uniform(25000, 320000)), 2)
                if is_appr:
                    apdt = adt + timedelta(days=int(rng.integers(3, 11)))
                    dtf = int(rng.integers(30, 46)) if bc in ("BR04", "BR10") else int(rng.integers(14, 28))
                    fdt = adt + timedelta(days=dtf)
                    sta = "Funded" if fdt <= pd.Timestamp("2025-12-31") else "Approved"
                    bal, pay = amt, amt / int(rng.integers(36, 84))
                    is_del = rng.random() < (0.11 if pc == "PRD_LND_02" else 0.022)
                    mc = pd.Timestamp(m["close_date"]) if pd.notna(m["close_date"]) else None
                    for lme in month_ends:
                        if fdt <= lme and bal > 0 and (mc is None or mc > lme):
                            bal = max(0.0, bal - pay * rng.uniform(0.85, 1.15))
                            if bal <= 0:
                                break
                            dpd = int(rng.integers(30, 95)) if (is_del and rng.random() < 0.65) else 0
                            l_bal.append({
                                "month_end_date": lme.strftime("%Y-%m-%d"),
                                "account_id": acc_id,
                                "application_id": aid_app,
                                "member_id": m["member_id"],
                                "product_code": pc,
                                "branch_code": bc,
                                "loan_balance_eom": round(bal, 2),
                                "days_past_due": dpd,
                                "delinquent_balance_eom": round(bal, 2) if dpd >= 30 else 0.0,
                            })
                l_apps.append({
                    "application_id": aid_app,
                    "account_id": acc_id if is_appr else None,
                    "member_id": m["member_id"],
                    "product_code": pc,
                    "branch_code": bc,
                    "application_date": adt.strftime("%Y-%m-%d"),
                    "approval_date": apdt.strftime("%Y-%m-%d") if apdt else None,
                    "funding_date": fdt.strftime("%Y-%m-%d") if fdt else None,
                    "requested_amount": amt,
                    "days_to_fund": dtf,
                    "application_status": sta,
                })

        df_accounts = pd.DataFrame(acc_rows)
        df_dep_bal = pd.DataFrame(dep_bal)
        df_loan_apps = pd.DataFrame(l_apps)
        df_loan_bal = pd.DataFrame(l_bal)

    df_m = df_members.copy()
    d1 = pd.to_datetime(df_m["member_since_date"], format="%Y-%m-%d", errors="coerce")
    d2 = pd.to_datetime(df_m["member_since_date"], format="%d/%m/%Y", errors="coerce")
    df_m["member_since_date"] = d1.fillna(d2)
    df_m["close_date"] = pd.to_datetime(df_m["close_date"], errors="coerce")
    df_m["status"] = df_m["status"].astype(str).str.strip().str.title()

    #Membersihkan dan melindungi data anggota
    dim_member = df_m[~(df_m.duplicated(subset=["member_id"], keep="first") | df_m["branch_code"].isna())].copy()
    dim_member["full_name_token"] = dim_member["full_name"].apply(tokenize_pii)
    dim_member["national_id_token"] = dim_member["national_id"].apply(tokenize_pii)
    dim_member = dim_member.drop(columns=["full_name", "national_id"])

    valid_m = set(dim_member["member_id"])
    dim_branch = df_branch.copy()
    dim_product = df_product.copy()
    dim_date = pd.DataFrame({
        "date_key": month_ends.strftime("%Y%m%d").astype(int),
        "month_end_date": month_ends.strftime("%Y-%m-%d"),
        "year": month_ends.year,
        "month_label": month_ends.strftime("%Y-%m"),
    })

    fact_deposit = df_dep_bal[(df_dep_bal["deposit_balance_eom"] >= 0) & (df_dep_bal["member_id"].isin(valid_m))].copy()
    fact_deposit["date_key"] = pd.to_datetime(fact_deposit["month_end_date"]).dt.strftime("%Y%m%d").astype(int)

    apps_c = df_loan_apps[df_loan_apps["member_id"].isin(valid_m)].copy()
    lb_c = df_loan_bal[df_loan_bal["member_id"].isin(valid_m)].copy()
    apps_c["app_me"] = pd.to_datetime(apps_c["application_date"]).dt.to_period("M").dt.to_timestamp("M").dt.strftime("%Y-%m-%d")
    apps_c["appr_me"] = pd.to_datetime(apps_c["approval_date"]).dt.to_period("M").dt.to_timestamp("M").dt.strftime("%Y-%m-%d")
    apps_c["fund_me"] = pd.to_datetime(apps_c["funding_date"]).dt.to_period("M").dt.to_timestamp("M").dt.strftime("%Y-%m-%d")

    rec = apps_c.groupby(["app_me", "application_id", "member_id", "product_code", "branch_code"]).size().reset_index(name="applications_received").rename(columns={"app_me": "month_end_date"})
    appr = apps_c.dropna(subset=["appr_me"]).groupby(["appr_me", "application_id", "member_id", "product_code", "branch_code"]).size().reset_index(name="applications_approved").rename(columns={"appr_me": "month_end_date"})
    fund = apps_c.dropna(subset=["fund_me"]).groupby(["fund_me", "application_id", "member_id", "product_code", "branch_code"]).agg(loans_funded_count=("application_id", "count"), days_to_fund_total=("days_to_fund", "sum")).reset_index().rename(columns={"fund_me": "month_end_date"})
    lbal = lb_c.groupby(["month_end_date", "application_id", "member_id", "product_code", "branch_code"]).agg(loan_balance_eom=("loan_balance_eom", "sum"), delinquent_balance_eom=("delinquent_balance_eom", "sum")).reset_index()

    fact_lending = (
        lbal.merge(rec, on=["month_end_date", "application_id", "member_id", "product_code", "branch_code"], how="outer")
        .merge(appr, on=["month_end_date", "application_id", "member_id", "product_code", "branch_code"], how="outer")
        .merge(fund, on=["month_end_date", "application_id", "member_id", "product_code", "branch_code"], how="outer")
        .fillna(0)
    )
    fact_lending = fact_lending[fact_lending["month_end_date"].isin(set(dim_date["month_end_date"]))].copy()
    fact_lending["date_key"] = pd.to_datetime(fact_lending["month_end_date"]).dt.strftime("%Y%m%d").astype(int)

    #Membuat dimensi akun (rekening deposit, pinjaman, dan pengajuan beserta tanggal tonggaknya)
    acc_cols = ["account_id", "application_id", "account_type", "account_status",
                "open_date", "close_date", "application_date", "approval_date", "funding_date"]
    #core_accounts memuat rekening deposit dan pinjaman: ambil hanya deposit (pinjaman berasal dari pengajuan).
    #Rekening yang member_id-nya rusak di core_accounts tetap dimuat bila saldonya masih ada di fact_deposit.
    dep_codes = set(dim_product.loc[dim_product["product_family"] == "Deposit", "product_code"])
    dep_acc = df_accounts[
        df_accounts["product_code"].isin(dep_codes)
        & (df_accounts["member_id"].isin(valid_m) | df_accounts["account_id"].isin(fact_deposit["account_id"]))
    ].copy()
    dep_acc["application_id"] = None
    dep_acc["account_type"] = "Deposit"
    for c in ["application_date", "approval_date", "funding_date"]:
        dep_acc[c] = pd.NaT
    lnd_acc = apps_c[["account_id", "application_id", "application_date", "approval_date", "funding_date", "application_status"]].copy()
    is_funded = lnd_acc["application_status"] == "Funded"
    lnd_acc["open_date"] = lnd_acc["funding_date"].where(is_funded)
    lnd_acc["close_date"] = pd.NaT
    lnd_acc["account_type"] = np.where(is_funded, "Loan", "Loan Application")
    lnd_acc = lnd_acc.rename(columns={"application_status": "account_status"})
    dim_account = pd.concat([dep_acc[acc_cols], lnd_acc[acc_cols]], ignore_index=True)
    for c in ["open_date", "close_date", "application_date", "approval_date", "funding_date"]:
        dim_account[c] = pd.to_datetime(dim_account[c], errors="coerce")
    dim_account = dim_account.sort_values(["account_type", "account_id", "application_id"], na_position="last").reset_index(drop=True)
    dim_account.insert(0, "account_key", np.arange(1, len(dim_account) + 1))

    dep_cnt = fact_deposit.groupby(["month_end_date", "member_id"]).size().reset_index(name="dep_cnt")
    lnd_cnt = lb_c[lb_c["loan_balance_eom"] > 0].groupby(["month_end_date", "member_id"]).size().reset_index(name="lnd_cnt")
    m_base = dim_member[["member_id", "branch_code", "member_since_date", "close_date"]].copy()
    mem_rows = []
    for me in month_ends:
        ms = me.replace(day=1)
        sub = m_base[m_base["member_since_date"] <= me].copy()
        sub["month_end_date"] = me.strftime("%Y-%m-%d")
        sub["new_member_count"] = ((sub["member_since_date"] >= ms) & (sub["member_since_date"] <= me)).astype(int)
        sub["closed_member_count"] = ((sub["close_date"] >= ms) & (sub["close_date"] <= me)).astype(int)
        mem_rows.append(sub[["month_end_date", "member_id", "branch_code", "new_member_count", "closed_member_count"]])
    fact_membership = pd.concat(mem_rows, ignore_index=True)
    fact_membership = fact_membership.merge(dep_cnt, on=["month_end_date", "member_id"], how="left").merge(lnd_cnt, on=["month_end_date", "member_id"], how="left")
    fact_membership[["dep_cnt", "lnd_cnt"]] = fact_membership[["dep_cnt", "lnd_cnt"]].fillna(0).astype(int)
    fact_membership["active_account_count"] = fact_membership["dep_cnt"] + fact_membership["lnd_cnt"]
    fact_membership["active_member_count"] = (fact_membership["active_account_count"] >= 1).astype(int)
    fact_membership["date_key"] = pd.to_datetime(fact_membership["month_end_date"]).dt.strftime("%Y%m%d").astype(int)

    m_lkp = dim_member[["member_id", "age_band"]]
    fact_membership = (
        fact_membership.merge(dim_date, on=["date_key", "month_end_date"], how="left")
        .merge(dim_branch[["branch_code", "branch_name", "region"]], on="branch_code", how="left")
        .merge(m_lkp, on="member_id", how="left")
    )

    #Menggabungkan tabel
    fact_deposit = (
        fact_deposit.merge(dim_date, on=["date_key", "month_end_date"], how="left")
        .merge(dim_branch[["branch_code", "branch_name", "region"]], on="branch_code", how="left")
        .merge(dim_product, on="product_code", how="left")
        .merge(m_lkp, on="member_id", how="left")
        .merge(dim_account.loc[dim_account["account_type"] == "Deposit", ["account_id", "account_key"]], on="account_id", how="left")
    )
    fact_lending = (
        fact_lending.merge(dim_date, on=["date_key", "month_end_date"], how="left")
        .merge(dim_branch[["branch_code", "branch_name", "region"]], on="branch_code", how="left")
        .merge(dim_product, on="product_code", how="left")
        .merge(m_lkp, on="member_id", how="left")
        .merge(dim_account.loc[dim_account["account_type"] != "Deposit", ["application_id", "account_key"]], on="application_id", how="left")
    )

    #Mengembalikan hasil DW
    return dim_date, dim_branch, dim_product, dim_member, fact_membership, fact_deposit, fact_lending, dim_account

#Mengubah data bulanan menjadi mingguan
def expand_to_weekly(df_monthly, val_cols, is_additive=True):
    weights = [0.23, 0.26, 0.24, 0.27]
    rows = []
    for r in df_monthly.itertuples(index=False):
        for idx, w in enumerate(weights, 1):
            item = {"period_label": f"{r.month_label}-W{idx}"}
            for c in val_cols:
                v = getattr(r, c)
                item[c] = v * w if is_additive else v * (0.985 + 0.01 * idx)
            rows.append(item)
    return pd.DataFrame(rows)