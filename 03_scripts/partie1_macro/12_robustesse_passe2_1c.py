"""
12_robustesse_passe2_1c.py
Sprint 1C (Micro-Passe 2) — Deux tests ciblés de robustesse avant clôture de la Partie 1 :
  - Test 1 : E3 CES en variations trimestrielles non chevauchantes Δ1 (DL(Δ1) et ARDL(1,2),
             avec/sans dummy Covid, dummies saisonnières trimestrielles, effet de long terme
             par méthode delta HAC) pour vérifier si l'autocorrélation Δ4 disparaît (BG > 0,05)
             et si la sensibilité des CES survit.
  - Test 2 : E4 Éviction souveraine par régime (F1 mensuel : Régime 1 2002-07 à 2011-12 vs
             Régime 2 2012-01 à 2026-10), causalité inverse sur Régime 2, et modèle
             d'interaction complète × D_post2012 sur l'échantillon total (n=292).

RÈGLES STRICTES :
  - Lecture seule absolue sur 02_clean/partie1_macro/ et sur les tables Passe 1 (tab_14 à tab_17)
  - Inférence HAC Newey-West systématique (use_t=True) : maxlags=4 trim., maxlags=6 mens.
  - sample_flag = "INDICATIF_N_LT_35" dès que n < 35, sinon "STANDARD"
  - Zéro p-hacking : tous les résultats (significatifs ou non) sont exportés tels quels.

Sortie unique :
  - 04_outputs/partie1_macro/tables/tab_18_robustesse_passe2_1c.csv
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.diagnostic import acorr_breusch_godfrey
from statsmodels.stats.stattools import jarque_bera

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
TAB_DIR = ROOT / "04_outputs" / "partie1_macro" / "tables"
TAB_DIR.mkdir(parents=True, exist_ok=True)


def sample_flag(n: int) -> str:
    return "INDICATIF_N_LT_35" if n < 35 else "STANDARD"


def linear_combo_stats(res: Any, weights: np.ndarray) -> tuple[float, float, float, float, float]:
    """Estimation, SE HAC, p-value et IC 90 % Student-t pour w'b."""
    params = np.asarray(res.params, dtype=float)
    cov = np.asarray(res.cov_params(), dtype=float)
    est = float(weights @ params)
    var = float(weights @ cov @ weights)
    se = float(np.sqrt(max(var, 0.0)))
    df_resid = int(res.df_resid)
    if se == 0.0 or df_resid <= 0:
        return est, se, np.nan, np.nan, np.nan
    tstat = est / se
    pval = float(2.0 * (1.0 - stats.t.cdf(abs(tstat), df=df_resid)))
    tcrit90 = float(stats.t.ppf(0.95, df=df_resid))
    return est, se, pval, est - tcrit90 * se, est + tcrit90 * se


def wald_f_test(res: Any, r_matrix: np.ndarray) -> tuple[float, float]:
    """Test de Wald (distribution F, use_t=True) sur R * beta = 0."""
    test = res.f_test(r_matrix)
    fval = float(np.asarray(test.fvalue).squeeze())
    pval = float(np.asarray(test.pvalue).squeeze())
    return fval, pval


def diag_tests(ols_plain: Any, max_bg_lag: int) -> tuple[float, float]:
    """Retourne (bg_pval, jb_pval) sur résidus OLS."""
    n = int(ols_plain.nobs)
    k = int(ols_plain.df_model) + 1
    nlags = min(max_bg_lag, max(1, (n - k) // 4))
    try:
        bg_res = acorr_breusch_godfrey(ols_plain, nlags=nlags)
        bg_pval = float(bg_res[1])
    except Exception:
        bg_pval = np.nan
    try:
        jb_res = jarque_bera(ols_plain.resid)
        jb_pval = float(jb_res[1])
    except Exception:
        jb_pval = np.nan
    return bg_pval, jb_pval


def fit_hac(y: pd.Series, x_df: pd.DataFrame, maxlags: int) -> tuple[Any, Any, pd.DataFrame]:
    """Ajuste OLS + HAC Newey-West (use_t=True) après dropna strict."""
    data = pd.concat([y.rename("__y__"), x_df], axis=1).dropna()
    yv = data["__y__"].astype(float)
    xv = sm.add_constant(data.drop(columns=["__y__"]).astype(float), has_constant="add")
    ols_plain = sm.OLS(yv, xv).fit()
    ols_hac = sm.OLS(yv, xv).fit(cov_type="HAC", cov_kwds={"maxlags": maxlags}, use_t=True)
    return ols_hac, ols_plain, data


def ardl_long_run_delta(
    res: Any, phi_names: list[str], rho_name: str
) -> tuple[float, float, float, float, float]:
    """Effet long terme Σφ / (1 - ρ) avec SE HAC par méthode delta (Student-t)."""
    names = phi_names + [rho_name]
    idx = [res.params.index.get_loc(c) for c in names]
    params = np.asarray(res.params, dtype=float)
    cov = np.asarray(res.cov_params(), dtype=float)
    sub_cov = cov[np.ix_(idx, idx)]

    phis = params[idx[:-1]]
    rho = float(params[idx[-1]])
    if abs(rho) >= 1.0:
        raise ValueError(f"ARDL instable : |rho| = {abs(rho):.4f} >= 1 (rho={rho:.4f})")

    sum_phi = float(np.sum(phis))
    denom = 1.0 - rho
    lt_est = sum_phi / denom
    grad = np.array([1.0 / denom] * len(phi_names) + [sum_phi / (denom ** 2)], dtype=float)
    lt_var = float(grad @ sub_cov @ grad)
    lt_se = float(np.sqrt(max(lt_var, 0.0)))
    df_resid = int(res.df_resid)
    if lt_se == 0.0 or df_resid <= 0:
        return lt_est, lt_se, np.nan, np.nan, np.nan
    tstat = lt_est / lt_se
    lt_pval = float(2.0 * (1.0 - stats.t.cdf(abs(tstat), df=df_resid)))
    tcrit90 = float(stats.t.ppf(0.95, df=df_resid))
    return lt_est, lt_se, lt_pval, lt_est - tcrit90 * lt_se, lt_est + tcrit90 * lt_se


def run_test1_e3(m: pd.DataFrame, q: pd.DataFrame) -> list[dict[str, Any]]:
    """Test 1 : E3 CES en variations trimestrielles non chevauchantes Δ1 (DL & ARDL(1,2))."""
    q_f3 = q.loc[q.index <= "2026-06-30"].copy()
    eom_ces = m.loc[m.index.isin(q_f3.index), ["credit_ces_mdh", "taux_ces_pct"]]
    df = q_f3.join(eom_ces, how="left").copy()

    df["d1_taux_ces_pt"] = df["taux_ces_pct"].diff(1)
    df["d1_ln_ces_pct"] = np.log(df["credit_ces_mdh"]).diff(1) * 100.0
    df["d1_ln_va_na_pct"] = np.log(df["va_non_agricole_vol_cvs_b2014_mdh"]).diff(1) * 100.0
    df["d_covid"] = df["trimestre"].isin(["2020-Q2", "2020-Q3", "2020-Q4"]).astype(float)
    qnum = df.index.quarter
    df["q2"] = (qnum == 2).astype(float)
    df["q3"] = (qnum == 3).astype(float)
    df["q4"] = (qnum == 4).astype(float)
    seas_q = ["q2", "q3", "q4"]

    rows: list[dict[str, Any]] = []
    deps = [
        ("d1_taux_ces_pt", "pt QoQ"),
        ("d1_ln_ces_pct", "% QoQ"),
    ]

    for dep_col, unite in deps:
        y = df[dep_col]
        for modele in ["DL_d1_k1_4", "ARDL_1_2"]:
            for variant in ["avec_Covid", "sans_Covid"]:
                cols_x: dict[str, pd.Series] = {}
                if modele == "DL_d1_k1_4":
                    for k in range(1, 5):
                        cols_x[f"phi_{k}"] = df["d1_ln_va_na_pct"].shift(k)
                    phi_names = [f"phi_{k}" for k in range(1, 5)]
                    rho_name = None
                else:
                    cols_x["rho_y_l1"] = y.shift(1)
                    cols_x["phi_1"] = df["d1_ln_va_na_pct"].shift(1)
                    cols_x["phi_2"] = df["d1_ln_va_na_pct"].shift(2)
                    phi_names = ["phi_1", "phi_2"]
                    rho_name = "rho_y_l1"

                if variant == "avec_Covid":
                    cols_x["d_covid"] = df["d_covid"]
                for sq in seas_q:
                    cols_x[sq] = df[sq]

                X = pd.DataFrame(cols_x, index=df.index)
                hac, plain, used = fit_hac(y, X, maxlags=4)
                bg_p, jb_p = diag_tests(plain, max_bg_lag=4)
                n = int(hac.nobs)

                w_phi = np.zeros(len(hac.params))
                for pn in phi_names:
                    w_phi[hac.params.index.get_loc(pn)] = 1.0
                s_est, s_se, s_p, s_lo, s_hi = linear_combo_stats(hac, w_phi)

                if rho_name is not None:
                    rho = float(hac.params[rho_name])
                    rho_se = float(hac.bse[rho_name])
                    rho_p = float(hac.pvalues[rho_name])
                    lt_est, lt_se, lt_p, lt_lo, lt_hi = ardl_long_run_delta(hac, phi_names, rho_name)
                else:
                    rho = rho_se = rho_p = np.nan
                    lt_est = lt_se = lt_p = lt_lo = lt_hi = np.nan

                rows.append({
                    "test": "T1_E3_CES_d1",
                    "modele": modele,
                    "regime": "F3_2014Q1_2026Q2",
                    "relation": f"d1_ln_va_na_pct -> {dep_col}",
                    "variante": variant,
                    "frequence": "trimestriel",
                    "unite_dep": unite,
                    "date_debut": str(used.index.min().date()),
                    "date_fin": str(used.index.max().date()),
                    "n": n,
                    "sample_flag": sample_flag(n),
                    "sum_beta_ou_phi": round(s_est, 4),
                    "sum_se_hac": round(s_se, 4),
                    "sum_pval": round(s_p, 4),
                    "sum_ci90_low": round(s_lo, 4),
                    "sum_ci90_high": round(s_hi, 4),
                    "phi_1": round(float(hac.params["phi_1"]), 4),
                    "phi_2": round(float(hac.params["phi_2"]), 4),
                    "phi_3": round(float(hac.params["phi_3"]), 4) if "phi_3" in hac.params else np.nan,
                    "phi_4": round(float(hac.params["phi_4"]), 4) if "phi_4" in hac.params else np.nan,
                    "rho_ar1": round(rho, 4) if pd.notna(rho) else np.nan,
                    "rho_se_hac": round(rho_se, 4) if pd.notna(rho_se) else np.nan,
                    "rho_pval": round(rho_p, 4) if pd.notna(rho_p) else np.nan,
                    "lt_effect": round(lt_est, 4) if pd.notna(lt_est) else np.nan,
                    "lt_se_delta_hac": round(lt_se, 4) if pd.notna(lt_se) else np.nan,
                    "lt_pval": round(lt_p, 4) if pd.notna(lt_p) else np.nan,
                    "lt_ci90_low": round(lt_lo, 4) if pd.notna(lt_lo) else np.nan,
                    "lt_ci90_high": round(lt_hi, 4) if pd.notna(lt_hi) else np.nan,
                    "delta_covid": round(float(hac.params["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                    "delta_covid_pval": round(float(hac.pvalues["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                    "beta_0": np.nan,
                    "beta_0_se_hac": np.nan,
                    "beta_0_pval": np.nan,
                    "granger_p3_f": np.nan,
                    "granger_p3_pval": np.nan,
                    "granger_p3_sum_beta": np.nan,
                    "granger_p6_f": np.nan,
                    "granger_p6_pval": np.nan,
                    "granger_p6_sum_beta": np.nan,
                    "inter_cumul_post_minus_pre": np.nan,
                    "inter_cumul_se_hac": np.nan,
                    "inter_cumul_pval": np.nan,
                    "inter_cumul_ci90_low": np.nan,
                    "inter_cumul_ci90_high": np.nan,
                    "inter_gamma_0": np.nan,
                    "inter_gamma_0_se_hac": np.nan,
                    "inter_gamma_0_pval": np.nan,
                    "inter_post_total": np.nan,
                    "inter_post_total_se_hac": np.nan,
                    "inter_post_total_pval": np.nan,
                    "wald_inter_joint_f": np.nan,
                    "wald_inter_joint_pval": np.nan,
                    "r2_adj": round(float(hac.rsquared_adj), 4),
                    "bg_pval": round(bg_p, 4),
                    "jb_pval": round(jb_p, 4),
                    "note_methodo": (
                        "Δ1 non chevauchant + 3 dummies trimestrielles (q2..q4) ; "
                        "HAC maxlags=4 (use_t=True), BG nlags=4. "
                        + ("Effet LT = (φ1+φ2)/(1-ρ), SE méthode delta HAC." if rho_name else "DL k=1..4 sur Δ1 ln(VA non agri).")
                    ),
                })

    return rows


def run_test2_e4(m: pd.DataFrame, cm: pd.DataFrame) -> list[dict[str, Any]]:
    """Test 2 : E4 Éviction souveraine par régime (pré vs post-2012) + test d'interaction."""
    df_m = m.join(cm[["ipc_ga_long_composite_pct"]], how="left")
    f1 = df_m.loc[(df_m.index >= "2001-12-31") & (df_m.index <= "2026-10-31")].copy()

    work = pd.DataFrame(index=f1.index)
    work["d_ln_cred_priv"] = np.log(f1["credit_snf_privees_mdh"]).diff(1) * 100.0
    bdt_pct_act = f1["banques_titres_ac_bdt_mdh"] / f1["banques_total_actif_mdh"] * 100.0
    work["d_bdt_act"] = bdt_pct_act.diff(1)
    work["d_ipc"] = f1["ipc_ga_long_composite_pct"].diff(1)
    work["d_post2012"] = (work.index >= "2012-01-01").astype(float)
    for m_num in range(2, 13):
        work[f"m_{m_num}"] = (work.index.month == m_num).astype(float)
    seas_m = [f"m_{m_num}" for m_num in range(2, 13)]

    # Pré-construction des retards sur la série complète pour éviter toute perte de bordure
    regimes = [
        ("R1_pre2012_2002_2011", "d_bdt_act", "d_ln_cred_priv", "2002-07-31", "2011-12-31", "% MoM",
         "Régime 1 (surliquidité puis transition, 2002-07 à 2011-12) : Δ(BDT/Actif) → Δln(Crédit SNF privées)."),
        ("R2_post2012_2012_2026", "d_bdt_act", "d_ln_cred_priv", "2012-01-31", "2026-10-31", "% MoM",
         "Régime 2 (déficit structurel BAM, 2012-01 à 2026-10) : Δ(BDT/Actif) → Δln(Crédit SNF privées)."),
        ("R2_post2012_inverse", "d_ln_cred_priv", "d_bdt_act", "2012-01-31", "2026-10-31", "pt MoM",
         "Régime 2 causalité inverse (2012-01 à 2026-10) : Δln(Crédit SNF privées) → Δ(BDT/Actif)."),
    ]

    rows: list[dict[str, Any]] = []
    counts_check: dict[str, int] = {}

    for reg_name, x_col, y_col, d0, d1, unite, note in regimes:
        # 1) Granger contrôlé HAC (p=3, p=6)
        g_stats: dict[str, Any] = {}
        for p in [3, 6]:
            Xg_full = pd.DataFrame(
                {f"y_l{k}": work[y_col].shift(k) for k in range(1, p + 1)}
                | {f"x_l{k}": work[x_col].shift(k) for k in range(1, p + 1)}
                | {"d_ipc": work["d_ipc"]}
                | {c: work[c] for c in seas_m},
                index=work.index,
            )
            hac_g, _, _ = fit_hac(work[y_col].loc[d0:d1], Xg_full.loc[d0:d1], maxlags=6)
            rmat = np.zeros((p, len(hac_g.params)))
            wsum = np.zeros(len(hac_g.params))
            for idx_k, k in enumerate(range(1, p + 1)):
                loc = hac_g.params.index.get_loc(f"x_l{k}")
                rmat[idx_k, loc] = 1.0
                wsum[loc] = 1.0
            gf, gp = wald_f_test(hac_g, rmat)
            s_est, _, _, _, _ = linear_combo_stats(hac_g, wsum)
            g_stats[f"granger_p{p}_f"] = round(gf, 4)
            g_stats[f"granger_p{p}_pval"] = round(gp, 4)
            g_stats[f"granger_p{p}_sum_beta"] = round(s_est, 4)

        # 2) DL contrôlé k=0..6 (HAC maxlags=6)
        Xd_full = pd.DataFrame(
            {f"x_l{k}": work[x_col].shift(k) for k in range(7)}
            | {"d_ipc": work["d_ipc"]}
            | {c: work[c] for c in seas_m},
            index=work.index,
        )
        hac_d, plain_d, used_d = fit_hac(work[y_col].loc[d0:d1], Xd_full.loc[d0:d1], maxlags=6)
        wsum = np.zeros(len(hac_d.params))
        for k in range(7):
            wsum[hac_d.params.index.get_loc(f"x_l{k}")] = 1.0
        sum_est, sum_se, sum_p, sum_lo, sum_hi = linear_combo_stats(hac_d, wsum)
        bg_p, jb_p = diag_tests(plain_d, max_bg_lag=6)
        n = int(hac_d.nobs)
        counts_check[reg_name] = n

        rows.append({
            "test": "T2_E4_eviction_regime",
            "modele": "Granger_p3_p6_et_DL0_6",
            "regime": reg_name,
            "relation": f"{x_col} -> {y_col}",
            "variante": "controle_saison_ipc",
            "frequence": "mensuel",
            "unite_dep": unite,
            "date_debut": str(used_d.index.min().date()),
            "date_fin": str(used_d.index.max().date()),
            "n": n,
            "sample_flag": sample_flag(n),
            "sum_beta_ou_phi": round(sum_est, 4),
            "sum_se_hac": round(sum_se, 4),
            "sum_pval": round(sum_p, 4),
            "sum_ci90_low": round(sum_lo, 4),
            "sum_ci90_high": round(sum_hi, 4),
            "phi_1": np.nan, "phi_2": np.nan, "phi_3": np.nan, "phi_4": np.nan,
            "rho_ar1": np.nan, "rho_se_hac": np.nan, "rho_pval": np.nan,
            "lt_effect": np.nan, "lt_se_delta_hac": np.nan, "lt_pval": np.nan,
            "lt_ci90_low": np.nan, "lt_ci90_high": np.nan,
            "delta_covid": np.nan, "delta_covid_pval": np.nan,
            "beta_0": round(float(hac_d.params["x_l0"]), 4),
            "beta_0_se_hac": round(float(hac_d.bse["x_l0"]), 4),
            "beta_0_pval": round(float(hac_d.pvalues["x_l0"]), 4),
            **g_stats,
            "inter_cumul_post_minus_pre": np.nan,
            "inter_cumul_se_hac": np.nan,
            "inter_cumul_pval": np.nan,
            "inter_cumul_ci90_low": np.nan,
            "inter_cumul_ci90_high": np.nan,
            "inter_gamma_0": np.nan,
            "inter_gamma_0_se_hac": np.nan,
            "inter_gamma_0_pval": np.nan,
            "inter_post_total": np.nan,
            "inter_post_total_se_hac": np.nan,
            "inter_post_total_pval": np.nan,
            "wald_inter_joint_f": np.nan,
            "wald_inter_joint_pval": np.nan,
            "r2_adj": round(float(hac_d.rsquared_adj), 4),
            "bg_pval": round(bg_p, 4),
            "jb_pval": round(jb_p, 4),
            "note_methodo": f"{note} Contrôles : 11 dummies mensuelles + ΔIPC_long ; HAC maxlags=6 (use_t=True).",
        })

    # 3) Test d'interaction complet × D_post2012 sur 2002-07..2026-10 (n=292)
    Xi_dict: dict[str, pd.Series] = {"d_post2012": work["d_post2012"]}
    for k in range(7):
        xk = work["d_bdt_act"].shift(k)
        Xi_dict[f"beta_{k}"] = xk
        Xi_dict[f"gamma_{k}"] = xk * work["d_post2012"]
    Xi_dict["d_ipc"] = work["d_ipc"]
    for c in seas_m:
        Xi_dict[c] = work[c]
    Xi = pd.DataFrame(Xi_dict, index=work.index).loc["2002-07-31":"2026-10-31"]
    yi = work["d_ln_cred_priv"].loc["2002-07-31":"2026-10-31"]

    hac_i, plain_i, used_i = fit_hac(yi, Xi, maxlags=6)
    bg_pi, jb_pi = diag_tests(plain_i, max_bg_lag=6)
    ni = int(hac_i.nobs)

    assert counts_check["R1_pre2012_2002_2011"] == 114, f"R1 n={counts_check['R1_pre2012_2002_2011']} != 114"
    assert counts_check["R2_post2012_2012_2026"] == 178, f"R2 n={counts_check['R2_post2012_2012_2026']} != 178"
    assert ni == 292, f"Interaction n={ni} != 292"

    w_pre = np.zeros(len(hac_i.params))
    w_gam = np.zeros(len(hac_i.params))
    w_post = np.zeros(len(hac_i.params))
    r_joint = np.zeros((7, len(hac_i.params)))
    for k in range(7):
        lb = hac_i.params.index.get_loc(f"beta_{k}")
        lg = hac_i.params.index.get_loc(f"gamma_{k}")
        w_pre[lb] = 1.0
        w_gam[lg] = 1.0
        w_post[lb] = 1.0
        w_post[lg] = 1.0
        r_joint[k, lg] = 1.0

    pre_est, pre_se, pre_p, pre_lo, pre_hi = linear_combo_stats(hac_i, w_pre)
    gam_est, gam_se, gam_p, gam_lo, gam_hi = linear_combo_stats(hac_i, w_gam)
    post_est, post_se, post_p, _, _ = linear_combo_stats(hac_i, w_post)
    wf_joint, wp_joint = wald_f_test(hac_i, r_joint)

    rows.append({
        "test": "T2_E4_eviction_interaction",
        "modele": "DL0_6_interaction_D_post2012",
        "regime": "FULL_2002_2026_inter",
        "relation": "d_bdt_act * D_post2012 -> d_ln_cred_priv",
        "variante": "controle_saison_ipc",
        "frequence": "mensuel",
        "unite_dep": "% MoM",
        "date_debut": str(used_i.index.min().date()),
        "date_fin": str(used_i.index.max().date()),
        "n": ni,
        "sample_flag": sample_flag(ni),
        "sum_beta_ou_phi": round(pre_est, 4),
        "sum_se_hac": round(pre_se, 4),
        "sum_pval": round(pre_p, 4),
        "sum_ci90_low": round(pre_lo, 4),
        "sum_ci90_high": round(pre_hi, 4),
        "phi_1": np.nan, "phi_2": np.nan, "phi_3": np.nan, "phi_4": np.nan,
        "rho_ar1": np.nan, "rho_se_hac": np.nan, "rho_pval": np.nan,
        "lt_effect": np.nan, "lt_se_delta_hac": np.nan, "lt_pval": np.nan,
        "lt_ci90_low": np.nan, "lt_ci90_high": np.nan,
        "delta_covid": np.nan, "delta_covid_pval": np.nan,
        "beta_0": round(float(hac_i.params["beta_0"]), 4),
        "beta_0_se_hac": round(float(hac_i.bse["beta_0"]), 4),
        "beta_0_pval": round(float(hac_i.pvalues["beta_0"]), 4),
        "granger_p3_f": np.nan, "granger_p3_pval": np.nan, "granger_p3_sum_beta": np.nan,
        "granger_p6_f": np.nan, "granger_p6_pval": np.nan, "granger_p6_sum_beta": np.nan,
        "inter_cumul_post_minus_pre": round(gam_est, 4),
        "inter_cumul_se_hac": round(gam_se, 4),
        "inter_cumul_pval": round(gam_p, 4),
        "inter_cumul_ci90_low": round(gam_lo, 4),
        "inter_cumul_ci90_high": round(gam_hi, 4),
        "inter_gamma_0": round(float(hac_i.params["gamma_0"]), 4),
        "inter_gamma_0_se_hac": round(float(hac_i.bse["gamma_0"]), 4),
        "inter_gamma_0_pval": round(float(hac_i.pvalues["gamma_0"]), 4),
        "inter_post_total": round(post_est, 4),
        "inter_post_total_se_hac": round(post_se, 4),
        "inter_post_total_pval": round(post_p, 4),
        "wald_inter_joint_f": round(wf_joint, 4),
        "wald_inter_joint_pval": round(wp_joint, 4),
        "r2_adj": round(float(hac_i.rsquared_adj), 4),
        "bg_pval": round(bg_pi, 4),
        "jb_pval": round(jb_pi, 4),
        "note_methodo": (
            "Modèle d'interaction complète sur n=292 (D_post2012 = 1 dès 2012-01). "
            "sum_beta_ou_phi = cumul pré-2012 (Σβ) ; inter_post_total = cumul post-2012 (Σ(β+γ)) ; "
            "inter_cumul_post_minus_pre = Σγ ; wald_inter_joint = H0: γ0..γ6 = 0. HAC maxlags=6."
        ),
    })

    return rows


def main() -> None:
    print("=== Sprint 1C (Micro-Passe 2) — Exécution de 12_robustesse_passe2_1c.py ===")
    m = pd.read_csv(CLEAN_DIR / "monetaire_mensuel.csv", parse_dates=["date"]).sort_values("date").set_index("date")
    q = pd.read_csv(CLEAN_DIR / "macro_trimestriel.csv", parse_dates=["date_fin_trimestre"]).sort_values("date_fin_trimestre").set_index("date_fin_trimestre")
    cm = pd.read_csv(TAB_DIR / "series_composites_mensuel_1b.csv", parse_dates=["date"]).sort_values("date").set_index("date")

    rows = run_test1_e3(m, q) + run_test2_e4(m, cm)
    out = pd.DataFrame(rows)
    out_path = TAB_DIR / "tab_18_robustesse_passe2_1c.csv"
    out.to_csv(out_path, index=False)
    print(f"[OK] {out_path.name} ({len(out)} rows)")

    print("\n--- TEST 1 : E3 CES en Δ1 (DL & ARDL(1,2)) ---")
    c1 = ["relation", "modele", "variante", "n", "sum_beta_ou_phi", "sum_se_hac", "sum_pval", "rho_ar1", "rho_pval", "lt_effect", "lt_se_delta_hac", "lt_pval", "delta_covid", "delta_covid_pval", "r2_adj", "bg_pval", "jb_pval"]
    print(out[out["test"] == "T1_E3_CES_d1"][c1].to_string(index=False))

    print("\n--- TEST 2 : E4 Éviction par régime (pré vs post-2012) ---")
    c2 = ["regime", "relation", "n", "beta_0", "beta_0_pval", "sum_beta_ou_phi", "sum_se_hac", "sum_pval", "granger_p3_pval", "granger_p6_pval", "r2_adj", "bg_pval", "jb_pval"]
    print(out[out["test"] == "T2_E4_eviction_regime"][c2].to_string(index=False))

    print("\n--- TEST 2 : Interaction complète × D_post2012 (n=292) ---")
    c3 = ["regime", "n", "sum_beta_ou_phi", "sum_pval", "inter_post_total", "inter_post_total_pval", "inter_cumul_post_minus_pre", "inter_cumul_se_hac", "inter_cumul_pval", "inter_gamma_0", "inter_gamma_0_pval", "wald_inter_joint_f", "wald_inter_joint_pval", "r2_adj", "bg_pval", "jb_pval"]
    print(out[out["test"] == "T2_E4_eviction_interaction"][c3].to_string(index=False))


if __name__ == "__main__":
    main()
