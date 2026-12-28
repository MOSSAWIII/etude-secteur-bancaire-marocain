"""
10_econometrics_1c.py
Sprint 1C (Passe 1) — Économétrie parcimonieuse, élasticités, retards distribués
et tests d'hypothèses (Partie 1 : Macroéconomie, politique monétaire et cycles de crédit).

RÈGLES STRICTES :
  - Lecture seule absolue sur 02_clean/partie1_macro/
  - Toutes les sorties sont écrites exclusivement dans 04_outputs/partie1_macro/tables/
  - Zéro imputation cachée : estimation uniquement sur les fenêtres natives propres
  - Écarts-types HAC Newey-West systématiques (use_t=True) :
      * maxlags=6 en mensuel
      * maxlags=4 en trimestriel
      * maxlags=2 en annuel
  - sample_flag = "INDICATIF_N_LT_35" dès que n < 35, sinon "STANDARD"
  - Rupture méthodologique 2018-Q1 sur les taux débiteurs : aucune différence à travers
    la rupture ; la robustesse combinée empile des différences internes avec dummy D_m2018.
  - Honnêteté statistique totale : tous les résultats (significatifs ou non) sont exportés.

Sorties :
  - tab_14_stationnarite_diagnostics.csv
  - tab_15_elasticites_credit_ces.csv
  - tab_15b_ces_decomposition_mensuelle.csv
  - tab_16_passthrough_dynamique.csv
  - tab_17_eviction_granger.csv
"""
from __future__ import annotations

import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.diagnostic import acorr_breusch_godfrey
from statsmodels.stats.stattools import jarque_bera
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.tools.sm_exceptions import InterpolationWarning

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
TAB_DIR = ROOT / "04_outputs" / "partie1_macro" / "tables"
TAB_DIR.mkdir(parents=True, exist_ok=True)

NOTE_T21 = (
    "Note T21 : dans les publications BAM m2018, ENF désigne le total "
    "(EEP publiques + privées) tandis que GE et TPME décomposent uniquement les ENF privées."
)


def sample_flag(n: int) -> str:
    return "INDICATIF_N_LT_35" if n < 35 else "STANDARD"


def linear_combo_stats(res: Any, weights: np.ndarray) -> tuple[float, float, float, float, float]:
    """Calcule estimation, SE HAC, p-value et IC 90 % pour une combinaison linéaire w'b (Student-t)."""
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
    """Retourne (bg_pval, jb_pval) sur les résidus OLS."""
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


def run_adf_kpss(series: pd.Series, label: str, freq: str, fenetre: str, transform: str, unite: str) -> dict[str, Any]:
    s = series.dropna().astype(float)
    n = len(s)
    if n < 15:
        return {
            "fenetre": fenetre, "frequence": freq, "serie": label,
            "transformation": transform, "unite": unite,
            "date_debut": str(s.index.min().date()) if n else "",
            "date_fin": str(s.index.max().date()) if n else "",
            "n_obs": n, "adf_stat": np.nan, "adf_pval": np.nan, "adf_lags": np.nan,
            "kpss_stat": np.nan, "kpss_pval": np.nan, "kpss_lags": np.nan,
            "verdict": "INSUFFISANT", "sample_flag": sample_flag(n),
        }
    adf_res = adfuller(s.values, autolag="AIC", regression="c")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InterpolationWarning)
        kpss_res = kpss(s.values, regression="c", nlags="auto")
    adf_stat, adf_pval, adf_lags = float(adf_res[0]), float(adf_res[1]), int(adf_res[2])
    kpss_stat, kpss_pval, kpss_lags = float(kpss_res[0]), float(kpss_res[1]), int(kpss_res[2])

    if adf_pval < 0.05 and kpss_pval >= 0.05:
        verdict = "I(0)"
    elif adf_pval >= 0.05 and kpss_pval < 0.05:
        verdict = "I(1)_ou_non_stationnaire"
    else:
        verdict = "ambigu"

    return {
        "fenetre": fenetre,
        "frequence": freq,
        "serie": label,
        "transformation": transform,
        "unite": unite,
        "date_debut": str(s.index.min().date()),
        "date_fin": str(s.index.max().date()),
        "n_obs": n,
        "adf_stat": round(adf_stat, 4),
        "adf_pval": round(adf_pval, 4),
        "adf_lags": adf_lags,
        "kpss_stat": round(kpss_stat, 4),
        "kpss_pval": round(kpss_pval, 4),
        "kpss_lags": kpss_lags,
        "verdict": verdict,
        "sample_flag": sample_flag(n),
    }


def load_datasets() -> dict[str, pd.DataFrame]:
    m = pd.read_csv(CLEAN_DIR / "monetaire_mensuel.csv", parse_dates=["date"]).sort_values("date").set_index("date")
    t = pd.read_csv(CLEAN_DIR / "taux_marches.csv", parse_dates=["date"]).sort_values("date").set_index("date")
    cm = pd.read_csv(TAB_DIR / "series_composites_mensuel_1b.csv", parse_dates=["date"]).sort_values("date").set_index("date")
    q = pd.read_csv(CLEAN_DIR / "macro_trimestriel.csv", parse_dates=["date_fin_trimestre"]).sort_values("date_fin_trimestre").set_index("date_fin_trimestre")
    a = pd.read_csv(CLEAN_DIR / "macro_annuel.csv").sort_values("annee").set_index("annee")
    ca = pd.read_csv(TAB_DIR / "series_composites_annuel_1b.csv").sort_values("annee").set_index("annee")

    # Assemblage mensuel unifié (sans modification des sources)
    df_m = m.join(t[[c for c in t.columns if c not in m.columns]], how="outer")
    df_m = df_m.join(cm[["ipc_ga_long_composite_pct", "td_reel_pct", "bdt_10a_reel_pct"]], how="left")
    df_m["credit_snf_hors_asf_mdh"] = df_m["credit_total_mdh"] - df_m["credit_asf_mdh"]
    df_m["bdt_pct_actif"] = df_m["banques_titres_ac_bdt_mdh"] / df_m["banques_total_actif_mdh"] * 100.0
    df_m["ref_bam_pct_actif"] = df_m["bam_creances_banques_mdh"] / df_m["banques_total_actif_mdh"] * 100.0
    df_m["cf_pct_m3"] = df_m["circulation_fiduciaire_mdh"] / df_m["m3_mdh"] * 100.0
    df_m["aor_pct_m3"] = df_m["aor_mdh"] / df_m["m3_mdh"] * 100.0

    # Agrégats trimestriels depuis le mensuel (fin de trimestre pour stocks, moyenne pour taux)
    stock_cols = [
        "credit_total_mdh", "credit_asf_mdh", "credit_snf_hors_asf_mdh",
        "credit_snf_privees_mdh", "credit_equipement_mdh", "credit_menages_mdh",
        "credit_ces_mdh", "taux_ces_pct",
    ]
    rate_cols = ["taux_directeur_long_pct", "td_reel_pct", "bdt_2a_pct"]
    df_m_q_eom = df_m[stock_cols].loc[df_m.index.isin(q.index)]
    assert len(df_m_q_eom) > 40, "Alignement fin de trimestre mensuel -> macro_trimestriel insuffisant"

    df_m_q_mean = df_m[rate_cols].resample("QE").mean()
    df_m_q_mean.columns = [c + "_qmean" for c in rate_cols]

    df_q = q.join(df_m_q_eom, how="left").join(df_m_q_mean, how="left")
    df_q["d_covid"] = df_q["trimestre"].isin(["2020-Q2", "2020-Q3", "2020-Q4"]).astype(int)

    # Annuel (stocks déc. uniquement)
    dec_m = df_m[df_m.index.month == 12].copy()
    dec_m["annee"] = dec_m.index.year
    dec_m = dec_m.set_index("annee")
    df_a = a.join(
        ca[["fbcf_nominal_b2014_retropole_mdh", "is_retropole", "td_reel_moy_annuel_pct"]],
        how="left",
    ).join(
        dec_m[["credit_snf_hors_asf_mdh", "credit_snf_privees_mdh", "credit_equipement_mdh"]],
        how="left",
    )
    df_a["d_covid_2020"] = (df_a.index == 2020).astype(int)

    return {"m": df_m, "q": df_q, "a": df_a}


def build_tab14(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_m, df_q = data["m"], data["q"]
    rows: list[dict[str, Any]] = []

    # 1) F3 trimestriel (2014-Q1..2026-Q2)
    f3 = df_q.loc[(df_q.index >= "2014-03-31") & (df_q.index <= "2026-06-30")]
    f3_specs = [
        ("ln_cred_snf_hors_asf", np.log(f3["credit_snf_hors_asf_mdh"]) * 100, "100*ln"),
        ("ln_cred_snf_privees", np.log(f3["credit_snf_privees_mdh"]) * 100, "100*ln"),
        ("ln_cred_equipement", np.log(f3["credit_equipement_mdh"]) * 100, "100*ln"),
        ("ln_cred_menages", np.log(f3["credit_menages_mdh"]) * 100, "100*ln"),
        ("ln_va_non_agri_vol", np.log(f3["va_non_agricole_vol_cvs_b2014_mdh"]) * 100, "100*ln"),
        ("ln_fbc_vol", np.log(f3["fbc_vol_cvs_b2014_mdh"]) * 100, "100*ln"),
        ("ln_rnbd", np.log(f3["rnbd_b2014_mdh"]) * 100, "100*ln"),
        ("td_reel_qmean", f3["td_reel_pct_qmean"], "%"),
        ("taux_ces_q", f3["taux_ces_pct"], "%"),
        ("ln_ces_q", np.log(f3["credit_ces_mdh"]) * 100, "100*ln"),
        ("bdt_2a_qmean", f3["bdt_2a_pct_qmean"], "%"),
    ]
    for name, s, unit in f3_specs:
        rows.append(run_adf_kpss(s, name, "trimestriel", "F3_2014Q1_2026Q2", "niveau", unit))
        rows.append(run_adf_kpss(s.diff(1), name, "trimestriel", "F3_2014Q1_2026Q2", "diff_1", f"d_{unit}"))
        rows.append(run_adf_kpss(s.diff(4), name, "trimestriel", "F3_2014Q1_2026Q2", "diff_4", f"d4_{unit}"))

    # 2) F4 trimestriel m2018 (2018-Q2..2026-Q3)
    f4 = df_q.loc[(df_q.index >= "2018-06-30") & (df_q.index <= "2026-09-30")]
    f4_specs = [
        ("td_qmean_m2018", f4["taux_directeur_long_pct_qmean"], "%"),
        ("taux_deb_global_m2018", f4["taux_deb_global_m2018_pct"], "%"),
        ("taux_deb_tresorerie_m2018", f4["taux_deb_tresorerie_m2018_pct"], "%"),
        ("taux_deb_equipement_m2018", f4["taux_deb_equipement_m2018_pct"], "%"),
        ("taux_deb_immobilier_m2018", f4["taux_deb_immobilier_m2018_pct"], "%"),
        ("taux_deb_conso_m2018", f4["taux_deb_conso_m2018_pct"], "%"),
        ("taux_deb_particuliers_m2018", f4["taux_deb_particuliers_m2018_pct"], "%"),
        ("taux_deb_tpme_m2018", f4["taux_deb_tpme_m2018_pct"], "%"),
    ]
    for name, s, unit in f4_specs:
        rows.append(run_adf_kpss(s, name, "trimestriel", "F4_m2018_2018Q2_2026Q3", "niveau", unit))
        rows.append(run_adf_kpss(s.diff(1), name, "trimestriel", "F4_m2018_2018Q2_2026Q3", "diff_1", f"d_{unit}"))

    # 3) F1 mensuel (2001-12..2026-10)
    f1 = df_m.loc[(df_m.index >= "2001-12-31") & (df_m.index <= "2026-10-31")]
    f1_specs = [
        ("ln_cred_snf_privees_m", np.log(f1["credit_snf_privees_mdh"]) * 100, "100*ln"),
        ("bdt_pct_actif", f1["bdt_pct_actif"], "%"),
        ("ref_bam_pct_actif", f1["ref_bam_pct_actif"], "%"),
        ("cf_pct_m3", f1["cf_pct_m3"], "%"),
        ("aor_pct_m3", f1["aor_pct_m3"], "%"),
        ("ipc_ga_long_composite", f1["ipc_ga_long_composite_pct"], "%"),
        ("taux_ces_m", f1["taux_ces_pct"], "%"),
        ("ln_ces_m", np.log(f1["credit_ces_mdh"]) * 100, "100*ln"),
    ]
    for name, s, unit in f1_specs:
        rows.append(run_adf_kpss(s, name, "mensuel", "F1_2001M12_2026M10", "niveau", unit))
        rows.append(run_adf_kpss(s.diff(1), name, "mensuel", "F1_2001M12_2026M10", "diff_1", f"d_{unit}"))
        rows.append(run_adf_kpss(s.diff(12), name, "mensuel", "F1_2001M12_2026M10", "diff_12", f"d12_{unit}"))

    # 4) BDT mensuel (2004-02..2026-12)
    bdt = df_m.loc[(df_m.index >= "2004-02-29") & (df_m.index <= "2026-12-31")]
    for name, col in [
        ("td_long_bdt", "taux_directeur_long_pct"),
        ("bdt_52s", "bdt_52s_pct"),
        ("bdt_2a", "bdt_2a_pct"),
        ("bdt_5a", "bdt_5a_pct"),
        ("bdt_10a", "bdt_10a_pct"),
    ]:
        s = bdt[col]
        rows.append(run_adf_kpss(s, name, "mensuel", "BDT_2004M02_2026M12", "niveau", "%"))
        rows.append(run_adf_kpss(s.diff(1), name, "mensuel", "BDT_2004M02_2026M12", "diff_1", "pt"))

    # 5) DAT mensuel (2013-09..2026-11)
    dat = df_m.loc[(df_m.index >= "2013-09-30") & (df_m.index <= "2026-11-30")]
    for name, col in [("taux_dat_6m", "taux_dat_6m_pct"), ("taux_dat_12m", "taux_dat_12m_pct")]:
        s = dat[col]
        rows.append(run_adf_kpss(s, name, "mensuel", "DAT_2013M09_2026M11", "niveau", "%"))
        rows.append(run_adf_kpss(s.diff(1), name, "mensuel", "DAT_2013M09_2026M11", "diff_1", "pt"))

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "tab_14_stationnarite_diagnostics.csv", index=False)
    return out


def build_tab15b_ces_decomp(df_m: pd.DataFrame) -> pd.DataFrame:
    """Décomposition algébrique exacte (Shapley symétrique) de Δ12 TauxCES (pb/pt)."""
    sub = df_m.loc[
        (df_m.index >= "2001-12-31") & (df_m.index <= "2026-10-31"),
        ["credit_ces_mdh", "credit_total_mdh", "taux_ces_pct"],
    ].copy()
    sub["ces_l12"] = sub["credit_ces_mdh"].shift(12)
    sub["cred_l12"] = sub["credit_total_mdh"].shift(12)
    sub["taux_ces_l12"] = sub["taux_ces_pct"].shift(12)
    sub = sub.dropna().copy()

    # Identité exacte sur taux recalculé T_t = CES_t / C_t * 100 (taux_ces_pct CSV arrondi à 1e-4)
    sub["taux_ces_calc_pct"] = sub["credit_ces_mdh"] / sub["credit_total_mdh"] * 100.0
    sub["taux_ces_calc_l12"] = sub["ces_l12"] / sub["cred_l12"] * 100.0
    sub["delta12_taux_ces_pt"] = sub["taux_ces_calc_pct"] - sub["taux_ces_calc_l12"]
    sub["contrib_numerateur_pt"] = 100.0 * (sub["credit_ces_mdh"] - sub["ces_l12"]) * 0.5 * (
        1.0 / sub["credit_total_mdh"] + 1.0 / sub["cred_l12"]
    )
    sub["contrib_denominateur_pt"] = 100.0 * 0.5 * (sub["credit_ces_mdh"] + sub["ces_l12"]) * (
        1.0 / sub["credit_total_mdh"] - 1.0 / sub["cred_l12"]
    )
    sub["residu_verif_pt"] = sub["delta12_taux_ces_pt"] - (
        sub["contrib_numerateur_pt"] + sub["contrib_denominateur_pt"]
    )
    max_res = float(sub["residu_verif_pt"].abs().max())
    max_round_gap = float(((sub["taux_ces_pct"] - sub["taux_ces_l12"]) - sub["delta12_taux_ces_pt"]).abs().max())
    assert max_res < 1e-9, f"Décomposition Shapley CES non exacte: max_res={max_res}"
    assert max_round_gap < 2e-4, f"Écart arrondi vs taux_ces_pct trop grand: {max_round_gap}"

    sub["ga_ces_encours_pct"] = (sub["credit_ces_mdh"] / sub["ces_l12"] - 1.0) * 100.0
    sub["ga_credit_total_pct"] = (sub["credit_total_mdh"] / sub["cred_l12"] - 1.0) * 100.0
    sub["d12_ln_ces_pct"] = np.log(sub["credit_ces_mdh"] / sub["ces_l12"]) * 100.0
    sub["d12_ln_credit_pct"] = np.log(sub["credit_total_mdh"] / sub["cred_l12"]) * 100.0

    cols = [
        "taux_ces_pct", "delta12_taux_ces_pt", "contrib_numerateur_pt",
        "contrib_denominateur_pt", "residu_verif_pt", "ga_ces_encours_pct",
        "ga_credit_total_pct", "d12_ln_ces_pct", "d12_ln_credit_pct",
        "credit_ces_mdh", "credit_total_mdh",
    ]
    out = sub[cols].reset_index().rename(columns={"date": "date"})
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    for c in cols:
        out[c] = out[c].round(6 if c == "residu_verif_pt" else 4)
    out.to_csv(TAB_DIR / "tab_15b_ces_decomposition_mensuelle.csv", index=False)
    print(f"[OK] tab_15b_ces_decomposition_mensuelle.csv ({len(out)} rows, max_res={max_res:.2e})")
    return out


def build_tab15(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_q, df_a = data["q"], data["a"]
    rows: list[dict[str, Any]] = []

    # ==================== BLOC E1 : F3 TRIMESTRIEL ====================
    q_f3 = df_q.loc[df_q.index <= "2026-06-30"].copy()
    d4_r_reel = q_f3["td_reel_pct_qmean"].diff(4)

    e1_pairs = [
        ("credit_snf_hors_asf", "credit_snf_hors_asf_mdh", "va_non_agricole_vol", "va_non_agricole_vol_cvs_b2014_mdh",
         "Crédit nominal SNF+ménages (hors ASF) sur VA non agricole vol. CVS B2014"),
        ("credit_snf_privees", "credit_snf_privees_mdh", "va_non_agricole_vol", "va_non_agricole_vol_cvs_b2014_mdh",
         "Crédit nominal SNF privées sur VA non agricole vol. CVS B2014"),
        ("credit_equipement", "credit_equipement_mdh", "fbc_vol", "fbc_vol_cvs_b2014_mdh",
         "Crédit nominal équipement sur FBC vol. CVS B2014"),
        ("credit_menages", "credit_menages_mdh", "rnbd_nominal", "rnbd_b2014_mdh",
         "Crédit nominal ménages sur RNBD nominal B2014"),
        ("credit_menages", "credit_menages_mdh", "va_non_agricole_vol", "va_non_agricole_vol_cvs_b2014_mdh",
         "Crédit nominal ménages sur VA non agricole vol. CVS B2014"),
    ]

    for y_name, y_col, x_name, x_col, note in e1_pairs:
        d4y = np.log(q_f3[y_col]).diff(4) * 100.0
        d4x = np.log(q_f3[x_col]).diff(4) * 100.0
        for variant in ["avec_Covid", "sans_Covid"]:
            X = pd.DataFrame({
                "x_l0": d4x,
                "x_l1": d4x.shift(1),
                "x_l2": d4x.shift(2),
                "r_reel_l1": d4_r_reel.shift(1),
            })
            if variant == "avec_Covid":
                X["d_covid"] = q_f3["d_covid"]
            hac, plain, used = fit_hac(d4y, X, maxlags=4)
            w_sum = np.zeros(len(hac.params))
            for cname in ["x_l0", "x_l1", "x_l2"]:
                w_sum[hac.params.index.get_loc(cname)] = 1.0
            sum_est, sum_se, sum_pval, sum_lo, sum_hi = linear_combo_stats(hac, w_sum)
            bg_p, jb_p = diag_tests(plain, max_bg_lag=4)
            n = int(hac.nobs)
            rows.append({
                "bloc": "E1_credit_cycle",
                "fenetre": "F3_trimestriel",
                "frequence": "trimestriel",
                "variable_dep": f"d4_ln_{y_name}_pct",
                "variable_exp": f"d4_ln_{x_name}_pct",
                "variante": variant,
                "date_debut": str(used.index.min().date()),
                "date_fin": str(used.index.max().date()),
                "n": n,
                "sample_flag": sample_flag(n),
                "beta_0": round(float(hac.params["x_l0"]), 4),
                "se_0": round(float(hac.bse["x_l0"]), 4),
                "pval_0": round(float(hac.pvalues["x_l0"]), 4),
                "beta_lag1": round(float(hac.params["x_l1"]), 4),
                "se_lag1": round(float(hac.bse["x_l1"]), 4),
                "beta_lag2": round(float(hac.params["x_l2"]), 4),
                "se_lag2": round(float(hac.bse["x_l2"]), 4),
                "beta_lag3": np.nan, "se_lag3": np.nan,
                "beta_lag4": np.nan, "se_lag4": np.nan,
                "cumul_sum_beta": round(sum_est, 4),
                "cumul_se_hac": round(sum_se, 4),
                "cumul_pval": round(sum_pval, 4),
                "cumul_ci90_low": round(sum_lo, 4),
                "cumul_ci90_high": round(sum_hi, 4),
                "gamma_taux_var": "d4_td_reel_l1",
                "gamma_taux": round(float(hac.params["r_reel_l1"]), 4),
                "gamma_taux_se": round(float(hac.bse["r_reel_l1"]), 4),
                "gamma_taux_pval": round(float(hac.pvalues["r_reel_l1"]), 4),
                "delta_covid": round(float(hac.params["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "delta_covid_se": round(float(hac.bse["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "delta_covid_pval": round(float(hac.pvalues["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "r2_adj": round(float(hac.rsquared_adj), 4),
                "f_stat": round(float(hac.fvalue), 4) if hac.fvalue is not None else np.nan,
                "bg_pval": round(bg_p, 4),
                "jb_pval": round(jb_p, 4),
                "note_methodo": f"{note} ; HAC maxlags=4 (use_t=True).",
            })

    # ==================== BLOC E1 ROBUSTESSE ANNUELLE (F2) ====================
    f2_specs = [
        ("credit_snf_hors_asf", "credit_snf_hors_asf_mdh", "pib_reel_wdi", df_a["pib_reel_croiss_wdi_pct"], 2002, 2025,
         "Robustesse annuelle F2 (2002–2025) : d_ln crédit SNF hors ASF sur croissance PIB réel WDI (retropolé B2014)."),
        ("credit_snf_privees", "credit_snf_privees_mdh", "pib_reel_wdi", df_a["pib_reel_croiss_wdi_pct"], 2002, 2025,
         "Robustesse annuelle F2 (2002–2025) : d_ln crédit SNF privées sur croissance PIB réel WDI (retropolé B2014)."),
        ("credit_equipement", "credit_equipement_mdh", "fbcf_nominal_retropole", np.log(df_a["fbcf_nominal_b2014_retropole_mdh"]).diff(1) * 100.0, 2008, 2025,
         "Robustesse annuelle F2 (2008–2025) : d_ln crédit équipement nominal sur d_ln FBCF nominale rétropolée B2014."),
    ]
    for y_name, y_col, x_name, x_ser, y0, y1, note in f2_specs:
        sub_a = df_a.loc[y0 - 1:y1].copy()
        d1y = np.log(sub_a[y_col]).diff(1) * 100.0
        x_s = x_ser.loc[y0 - 1:y1]
        dr = sub_a["td_reel_moy_annuel_pct"].diff(1)
        for variant in ["avec_Covid", "sans_Covid"]:
            X = pd.DataFrame({
                "x_l0": x_s,
                "x_l1": x_s.shift(1),
                "r_reel_l1": dr.shift(1),
            })
            if variant == "avec_Covid":
                X["d_covid"] = sub_a["d_covid_2020"]
            X = X.loc[y0:y1]
            yv = d1y.loc[y0:y1]
            hac, plain, used = fit_hac(yv, X, maxlags=2)
            w_sum = np.zeros(len(hac.params))
            for cname in ["x_l0", "x_l1"]:
                w_sum[hac.params.index.get_loc(cname)] = 1.0
            sum_est, sum_se, sum_pval, sum_lo, sum_hi = linear_combo_stats(hac, w_sum)
            bg_p, jb_p = diag_tests(plain, max_bg_lag=2)
            n = int(hac.nobs)
            rows.append({
                "bloc": "E1_robustesse_annuelle",
                "fenetre": f"F2_annuel_{y0}_{y1}",
                "frequence": "annuel",
                "variable_dep": f"d1_ln_{y_name}_pct",
                "variable_exp": x_name,
                "variante": variant,
                "date_debut": f"{int(used.index.min())}",
                "date_fin": f"{int(used.index.max())}",
                "n": n,
                "sample_flag": sample_flag(n),
                "beta_0": round(float(hac.params["x_l0"]), 4),
                "se_0": round(float(hac.bse["x_l0"]), 4),
                "pval_0": round(float(hac.pvalues["x_l0"]), 4),
                "beta_lag1": round(float(hac.params["x_l1"]), 4),
                "se_lag1": round(float(hac.bse["x_l1"]), 4),
                "beta_lag2": np.nan, "se_lag2": np.nan,
                "beta_lag3": np.nan, "se_lag3": np.nan,
                "beta_lag4": np.nan, "se_lag4": np.nan,
                "cumul_sum_beta": round(sum_est, 4),
                "cumul_se_hac": round(sum_se, 4),
                "cumul_pval": round(sum_pval, 4),
                "cumul_ci90_low": round(sum_lo, 4),
                "cumul_ci90_high": round(sum_hi, 4),
                "gamma_taux_var": "d1_td_reel_l1",
                "gamma_taux": round(float(hac.params["r_reel_l1"]), 4),
                "gamma_taux_se": round(float(hac.bse["r_reel_l1"]), 4),
                "gamma_taux_pval": round(float(hac.pvalues["r_reel_l1"]), 4),
                "delta_covid": round(float(hac.params["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "delta_covid_se": round(float(hac.bse["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "delta_covid_pval": round(float(hac.pvalues["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "r2_adj": round(float(hac.rsquared_adj), 4),
                "f_stat": round(float(hac.fvalue), 4) if hac.fvalue is not None else np.nan,
                "bg_pval": round(bg_p, 4),
                "jb_pval": round(jb_p, 4),
                "note_methodo": f"{note} ; HAC maxlags=2 (use_t=True).",
            })

    # ==================== BLOC E3 : CES SUR F3 ====================
    g_va_na = q_f3["va_non_agricole_ga_b2014_pct"]
    d4_bdt2a = q_f3["bdt_2a_pct_qmean"].diff(4)
    ces_deps = [
        ("d4_taux_ces_pt", q_f3["taux_ces_pct"].diff(4),
         "DL sur Δ4 TauxCES (pt) vs g_VA_non_agri (k=1..4) et Δ4 BDT 2A (t-2) ; sans rupture 2018."),
        ("d4_ln_ces_pct", np.log(q_f3["credit_ces_mdh"]).diff(4) * 100.0,
         "DL sur Δ4 ln(Encours CES) (%) vs g_VA_non_agri (k=1..4) et Δ4 BDT 2A (t-2) ; isole l'effet numérateur."),
    ]
    for dep_name, dep_s, note in ces_deps:
        for variant in ["avec_Covid", "sans_Covid"]:
            X = pd.DataFrame({
                "x_l1": g_va_na.shift(1),
                "x_l2": g_va_na.shift(2),
                "x_l3": g_va_na.shift(3),
                "x_l4": g_va_na.shift(4),
                "bdt2a_l2": d4_bdt2a.shift(2),
            })
            if variant == "avec_Covid":
                X["d_covid"] = q_f3["d_covid"]
            hac, plain, used = fit_hac(dep_s, X, maxlags=4)
            w_sum = np.zeros(len(hac.params))
            for cname in ["x_l1", "x_l2", "x_l3", "x_l4"]:
                w_sum[hac.params.index.get_loc(cname)] = 1.0
            sum_est, sum_se, sum_pval, sum_lo, sum_hi = linear_combo_stats(hac, w_sum)
            bg_p, jb_p = diag_tests(plain, max_bg_lag=4)
            n = int(hac.nobs)
            rows.append({
                "bloc": "E3_ces_sensibilite",
                "fenetre": "F3_trimestriel",
                "frequence": "trimestriel",
                "variable_dep": dep_name,
                "variable_exp": "va_non_agricole_ga_b2014_pct",
                "variante": variant,
                "date_debut": str(used.index.min().date()),
                "date_fin": str(used.index.max().date()),
                "n": n,
                "sample_flag": sample_flag(n),
                "beta_0": np.nan, "se_0": np.nan, "pval_0": np.nan,
                "beta_lag1": round(float(hac.params["x_l1"]), 4),
                "se_lag1": round(float(hac.bse["x_l1"]), 4),
                "beta_lag2": round(float(hac.params["x_l2"]), 4),
                "se_lag2": round(float(hac.bse["x_l2"]), 4),
                "beta_lag3": round(float(hac.params["x_l3"]), 4),
                "se_lag3": round(float(hac.bse["x_l3"]), 4),
                "beta_lag4": round(float(hac.params["x_l4"]), 4),
                "se_lag4": round(float(hac.bse["x_l4"]), 4),
                "cumul_sum_beta": round(sum_est, 4),
                "cumul_se_hac": round(sum_se, 4),
                "cumul_pval": round(sum_pval, 4),
                "cumul_ci90_low": round(sum_lo, 4),
                "cumul_ci90_high": round(sum_hi, 4),
                "gamma_taux_var": "d4_bdt_2a_l2",
                "gamma_taux": round(float(hac.params["bdt2a_l2"]), 4),
                "gamma_taux_se": round(float(hac.bse["bdt2a_l2"]), 4),
                "gamma_taux_pval": round(float(hac.pvalues["bdt2a_l2"]), 4),
                "delta_covid": round(float(hac.params["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "delta_covid_se": round(float(hac.bse["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "delta_covid_pval": round(float(hac.pvalues["d_covid"]), 4) if variant == "avec_Covid" else np.nan,
                "r2_adj": round(float(hac.rsquared_adj), 4),
                "f_stat": round(float(hac.fvalue), 4) if hac.fvalue is not None else np.nan,
                "bg_pval": round(bg_p, 4),
                "jb_pval": round(jb_p, 4),
                "note_methodo": f"{note} ; HAC maxlags=4 (use_t=True).",
            })

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "tab_15_elasticites_credit_ces.csv", index=False)
    print(f"[OK] tab_15_elasticites_credit_ces.csv ({len(out)} rows)")
    return out


def build_tab16(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_m, df_q = data["m"], data["q"]
    rows: list[dict[str, Any]] = []

    # ==================== ÉTAPE 1 : MENSUEL (BDT & DAT) ====================
    d_td = df_m["taux_directeur_long_pct"].diff(1)
    d_td_pos = d_td.clip(lower=0.0)
    d_td_neg = d_td.clip(upper=0.0)  # <= 0 ; theta_neg > 0 signifie baisse de Y lors d'une baisse de TD

    m_series = [
        ("bdt_52s", "bdt_52s_pct", "2004-03-31", "2026-12-31", "BDT"),
        ("bdt_2a", "bdt_2a_pct", "2004-03-31", "2026-12-31", "BDT"),
        ("bdt_5a", "bdt_5a_pct", "2004-03-31", "2026-12-31", "BDT"),
        ("bdt_10a", "bdt_10a_pct", "2004-03-31", "2026-12-31", "BDT"),
        ("dat_6m", "taux_dat_6m_pct", "2013-10-31", "2026-11-30", "DAT"),
        ("dat_12m", "taux_dat_12m_pct", "2013-10-31", "2026-11-30", "DAT"),
    ]

    for label, col, d0, d1, grp in m_series:
        dy = df_m[col].diff(1).loc[d0:d1]
        d_td_win = d_td.loc[d0:d1]
        n_pos = int((d_td_win > 0).sum())
        n_neg = int((d_td_win < 0).sum())
        pos_cum_pt = float(d_td_win[d_td_win > 0].sum())
        neg_cum_pt = float(d_td_win[d_td_win < 0].sum())

        # Symétrique DL k=0..6
        X_sym = pd.DataFrame({f"td_l{k}": d_td.shift(k) for k in range(7)}).loc[d0:d1]
        hac, plain, used = fit_hac(dy, X_sym, maxlags=6)
        bg_p, jb_p = diag_tests(plain, max_bg_lag=6)
        n = int(hac.nobs)
        for h in [0, 1, 3, 6]:
            w = np.zeros(len(hac.params))
            for k in range(h + 1):
                w[hac.params.index.get_loc(f"td_l{k}")] = 1.0
            est, se, pval, lo, hi = linear_combo_stats(hac, w)
            rows.append({
                "etape": f"E2_mensuel_{grp}",
                "modele": "symetrique_DL0_6",
                "frequence": "mensuel",
                "variable_dep": label,
                "horizon_num": h,
                "horizon_label": f"M+{h}",
                "date_debut": str(used.index.min().date()),
                "date_fin": str(used.index.max().date()),
                "n": n,
                "n_pos_td": n_pos,
                "n_neg_td": n_neg,
                "sample_flag": sample_flag(n),
                "cumul_pb_pour_100pb": round(est * 100.0, 2),
                "se_hac_pb": round(se * 100.0, 2),
                "ci90_low_pb": round(lo * 100.0, 2),
                "ci90_high_pb": round(hi * 100.0, 2),
                "pval": round(pval, 4),
                "r2_adj": round(float(hac.rsquared_adj), 4),
                "bg_pval": round(bg_p, 4),
                "jb_pval": round(jb_p, 4),
                "wald_asym_f": np.nan,
                "wald_asym_pval": np.nan,
                "dummy_m2018_pb": np.nan,
                "note_methodo": (
                    f"DL mensuel k=0..6 HAC maxlags=6 ; sur la fenêtre : "
                    f"{n_pos} hausses (+{pos_cum_pt:.2f} pt) et {n_neg} baisses ({neg_cum_pt:.2f} pt)."
                ),
            })

        # Asymétrique DL k=0..6 (hausses ΔTD+ vs baisses ΔTD-)
        X_asym = pd.DataFrame(
            {f"pos_l{k}": d_td_pos.shift(k) for k in range(7)}
            | {f"neg_l{k}": d_td_neg.shift(k) for k in range(7)}
        ).loc[d0:d1]
        hac_a, plain_a, used_a = fit_hac(dy, X_asym, maxlags=6)
        bg_pa, jb_pa = diag_tests(plain_a, max_bg_lag=6)
        na = int(hac_a.nobs)

        r_diff = np.zeros((1, len(hac_a.params)))
        for k in range(7):
            r_diff[0, hac_a.params.index.get_loc(f"pos_l{k}")] = 1.0
            r_diff[0, hac_a.params.index.get_loc(f"neg_l{k}")] = -1.0
        wf, wp = wald_f_test(hac_a, r_diff)

        for sign_mode, prefix in [("asym_hausse_M", "pos_l"), ("asym_baisse_M", "neg_l")]:
            for h in [0, 1, 3, 6]:
                w = np.zeros(len(hac_a.params))
                for k in range(h + 1):
                    w[hac_a.params.index.get_loc(f"{prefix}{k}")] = 1.0
                est, se, pval, lo, hi = linear_combo_stats(hac_a, w)
                rows.append({
                    "etape": f"E2_mensuel_{grp}",
                    "modele": sign_mode,
                    "frequence": "mensuel",
                    "variable_dep": label,
                    "horizon_num": h,
                    "horizon_label": f"M+{h}",
                    "date_debut": str(used_a.index.min().date()),
                    "date_fin": str(used_a.index.max().date()),
                    "n": na,
                    "n_pos_td": n_pos,
                    "n_neg_td": n_neg,
                    "sample_flag": sample_flag(na),
                    "cumul_pb_pour_100pb": round(est * 100.0, 2),
                    "se_hac_pb": round(se * 100.0, 2),
                    "ci90_low_pb": round(lo * 100.0, 2),
                    "ci90_high_pb": round(hi * 100.0, 2),
                    "pval": round(pval, 4),
                    "r2_adj": round(float(hac_a.rsquared_adj), 4),
                    "bg_pval": round(bg_pa, 4),
                    "jb_pval": round(jb_pa, 4),
                    "wald_asym_f": round(wf, 4) if h == 6 else np.nan,
                    "wald_asym_pval": round(wp, 4) if h == 6 else np.nan,
                    "dummy_m2018_pb": np.nan,
                    "note_methodo": (
                        f"Asymétrie ΔTD+ vs ΔTD- (faible puissance sur hausses : n_pos={n_pos}, "
                        f"+{pos_cum_pt:.2f} pt vs n_neg={n_neg}, {neg_cum_pt:.2f} pt). "
                        f"Test Wald égalité cumul M+6 rapporté sur la ligne M+6."
                    ),
                })

    # ==================== ÉTAPE 2 : TRIMESTRIEL F4 m2018 ====================
    d_td_q = df_q["taux_directeur_long_pct_qmean"].diff(1)
    f4_series = [
        ("global", "taux_deb_global_m2018_pct", "F4 m2018 natif (2018-Q3..2026-Q3)."),
        ("tresorerie", "taux_deb_tresorerie_m2018_pct", "F4 m2018 natif (2018-Q3..2026-Q3)."),
        ("equipement", "taux_deb_equipement_m2018_pct", "F4 m2018 natif (2018-Q3..2026-Q3)."),
        ("immobilier", "taux_deb_immobilier_m2018_pct", "F4 m2018 natif (2018-Q3..2026-Q3)."),
        ("conso", "taux_deb_conso_m2018_pct", "F4 m2018 natif (2018-Q3..2026-Q3)."),
        ("particuliers", "taux_deb_particuliers_m2018_pct", "F4 m2018 natif (2018-Q3..2026-Q3)."),
        ("tpme", "taux_deb_tpme_m2018_pct", f"F4 m2018 natif (2018-Q3..2026-Q3). {NOTE_T21}"),
    ]
    for label, col, note in f4_series:
        dy = df_q[col].diff(1)
        X = pd.DataFrame({f"td_l{k}": d_td_q.shift(k) for k in range(4)})
        hac, plain, used = fit_hac(dy, X, maxlags=4)
        bg_p, jb_p = diag_tests(plain, max_bg_lag=4)
        n = int(hac.nobs)
        d_td_u = d_td_q.loc[used.index]
        for h in [0, 1, 2, 3]:
            w = np.zeros(len(hac.params))
            for k in range(h + 1):
                w[hac.params.index.get_loc(f"td_l{k}")] = 1.0
            est, se, pval, lo, hi = linear_combo_stats(hac, w)
            rows.append({
                "etape": "E2_trimestriel_F4_m2018",
                "modele": "symetrique_DL0_3",
                "frequence": "trimestriel",
                "variable_dep": f"deb_{label}",
                "horizon_num": h,
                "horizon_label": f"T+{h}",
                "date_debut": str(used.index.min().date()),
                "date_fin": str(used.index.max().date()),
                "n": n,
                "n_pos_td": int((d_td_u > 0).sum()),
                "n_neg_td": int((d_td_u < 0).sum()),
                "sample_flag": sample_flag(n),
                "cumul_pb_pour_100pb": round(est * 100.0, 2),
                "se_hac_pb": round(se * 100.0, 2),
                "ci90_low_pb": round(lo * 100.0, 2),
                "ci90_high_pb": round(hi * 100.0, 2),
                "pval": round(pval, 4),
                "r2_adj": round(float(hac.rsquared_adj), 4),
                "bg_pval": round(bg_p, 4),
                "jb_pval": round(jb_p, 4),
                "wald_asym_f": np.nan,
                "wald_asym_pval": np.nan,
                "dummy_m2018_pb": np.nan,
                "note_methodo": f"{note} HAC maxlags=4 (use_t=True).",
            })

    # ==================== ROBUSTESSE pre2018 + m2018 AVEC D_m2018 ====================
    common_5 = [
        ("global", "taux_deb_global_pre2018_pct", "taux_deb_global_m2018_pct"),
        ("tresorerie", "taux_deb_tresorerie_pre2018_pct", "taux_deb_tresorerie_m2018_pct"),
        ("equipement", "taux_deb_equipement_pre2018_pct", "taux_deb_equipement_m2018_pct"),
        ("immobilier", "taux_deb_immobilier_pre2018_pct", "taux_deb_immobilier_m2018_pct"),
        ("conso", "taux_deb_conso_pre2018_pct", "taux_deb_conso_m2018_pct"),
    ]
    for label, col_pre, col_m18 in common_5:
        dy_pre = df_q[col_pre].diff(1).dropna()  # 2010-Q2..2017-Q4 uniquement
        dy_m18 = df_q[col_m18].diff(1).dropna()  # 2018-Q3..2026-Q3 uniquement (2018-Q1 et 2018-Q2 exclues)
        dy_comb = pd.concat([dy_pre, dy_m18]).sort_index()
        d_m2018 = pd.Series(0, index=dy_comb.index, dtype=float)
        d_m2018.loc[dy_m18.index] = 1.0
        X = pd.DataFrame({f"td_l{k}": d_td_q.reindex(dy_comb.index).shift(k) for k in range(4)})
        # Recalcule proprement les retards de d_td_q sur l'index complet AVANT de filtrer dy_comb
        x_full = pd.DataFrame({f"td_l{k}": d_td_q.shift(k) for k in range(4)}).reindex(dy_comb.index)
        x_full["d_m2018"] = d_m2018
        hac, plain, used = fit_hac(dy_comb, x_full, maxlags=4)
        bg_p, jb_p = diag_tests(plain, max_bg_lag=4)
        n = int(hac.nobs)
        d_td_u = d_td_q.loc[used.index]
        for h in [0, 1, 2, 3]:
            w = np.zeros(len(hac.params))
            for k in range(h + 1):
                w[hac.params.index.get_loc(f"td_l{k}")] = 1.0
            est, se, pval, lo, hi = linear_combo_stats(hac, w)
            rows.append({
                "etape": "E2_robustesse_pre2018_m2018",
                "modele": "symetrique_DL0_3_Dm2018",
                "frequence": "trimestriel",
                "variable_dep": f"deb_{label}",
                "horizon_num": h,
                "horizon_label": f"T+{h}",
                "date_debut": str(used.index.min().date()),
                "date_fin": str(used.index.max().date()),
                "n": n,
                "n_pos_td": int((d_td_u > 0).sum()),
                "n_neg_td": int((d_td_u < 0).sum()),
                "sample_flag": sample_flag(n),
                "cumul_pb_pour_100pb": round(est * 100.0, 2),
                "se_hac_pb": round(se * 100.0, 2),
                "ci90_low_pb": round(lo * 100.0, 2),
                "ci90_high_pb": round(hi * 100.0, 2),
                "pval": round(pval, 4),
                "r2_adj": round(float(hac.rsquared_adj), 4),
                "bg_pval": round(bg_p, 4),
                "jb_pval": round(jb_p, 4),
                "wald_asym_f": np.nan,
                "wald_asym_pval": np.nan,
                "dummy_m2018_pb": round(float(hac.params["d_m2018"]) * 100.0, 2),
                "note_methodo": (
                    "Empilement de différences internes pre2018 (2010-Q2..2017-Q4) et m2018 "
                    "(2018-Q3..2026-Q3) avec dummy D_m2018 ; 2018-Q1 et 2018-Q2 exclues (aucune diff à travers rupture)."
                ),
            })

    # ==================== ANNEXE INDICATIVE GE & ENF (n=19) ====================
    for label, col in [("ge", "taux_deb_ge_m2018_pct"), ("enf", "taux_deb_enf_m2018_pct")]:
        dy = df_q[col].diff(1)
        X = pd.DataFrame({f"td_l{k}": d_td_q.shift(k) for k in range(4)})
        hac, plain, used = fit_hac(dy, X, maxlags=4)
        bg_p, jb_p = diag_tests(plain, max_bg_lag=4)
        n = int(hac.nobs)
        d_td_u = d_td_q.loc[used.index]
        for h in [0, 1, 2, 3]:
            w = np.zeros(len(hac.params))
            for k in range(h + 1):
                w[hac.params.index.get_loc(f"td_l{k}")] = 1.0
            est, se, pval, lo, hi = linear_combo_stats(hac, w)
            rows.append({
                "etape": "E2_annexe_indicative_GE_ENF",
                "modele": "symetrique_DL0_3",
                "frequence": "trimestriel",
                "variable_dep": f"deb_{label}",
                "horizon_num": h,
                "horizon_label": f"T+{h}",
                "date_debut": str(used.index.min().date()),
                "date_fin": str(used.index.max().date()),
                "n": n,
                "n_pos_td": int((d_td_u > 0).sum()),
                "n_neg_td": int((d_td_u < 0).sum()),
                "sample_flag": sample_flag(n),
                "cumul_pb_pour_100pb": round(est * 100.0, 2),
                "se_hac_pb": round(se * 100.0, 2),
                "ci90_low_pb": round(lo * 100.0, 2),
                "ci90_high_pb": round(hi * 100.0, 2),
                "pval": round(pval, 4),
                "r2_adj": round(float(hac.rsquared_adj), 4),
                "bg_pval": round(bg_p, 4),
                "jb_pval": round(jb_p, 4),
                "wald_asym_f": np.nan,
                "wald_asym_pval": np.nan,
                "dummy_m2018_pb": np.nan,
                "note_methodo": f"Annexe indicative très petit échantillon (n={n}). {NOTE_T21}",
            })

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "tab_16_passthrough_dynamique.csv", index=False)
    print(f"[OK] tab_16_passthrough_dynamique.csv ({len(out)} rows)")
    return out


def build_tab17(df_m: pd.DataFrame) -> pd.DataFrame:
    f1 = df_m.loc[(df_m.index >= "2001-12-31") & (df_m.index <= "2026-10-31")].copy()
    work = pd.DataFrame(index=f1.index)
    work["d_ln_cred_priv"] = np.log(f1["credit_snf_privees_mdh"]).diff(1) * 100.0
    work["d_bdt_act"] = f1["bdt_pct_actif"].diff(1)
    work["d_ref_act"] = f1["ref_bam_pct_actif"].diff(1)
    work["d_cf_m3"] = f1["cf_pct_m3"].diff(1)
    work["d_aor_m3"] = f1["aor_pct_m3"].diff(1)
    work["d_ipc"] = f1["ipc_ga_long_composite_pct"].diff(1)
    for m_num in range(2, 13):
        work[f"m_{m_num}"] = (work.index.month == m_num).astype(float)
    seas_cols = [f"m_{m_num}" for m_num in range(2, 13)]

    pairs = [
        ("eviction_bdt_vers_credit_priv", "d_bdt_act", "d_ln_cred_priv",
         "Test d'éviction souveraine : Δ(BDT/Actif) → Δln(Crédit SNF privées)."),
        ("eviction_credit_priv_vers_bdt", "d_ln_cred_priv", "d_bdt_act",
         "Causalité inverse : Δln(Crédit SNF privées) → Δ(BDT/Actif)."),
        ("refinancement_vers_credit_priv", "d_ref_act", "d_ln_cred_priv",
         "Canal liquidité BAM : Δ(Refinancement BAM/Actif) → Δln(Crédit SNF privées)."),
        ("credit_priv_vers_refinancement", "d_ln_cred_priv", "d_ref_act",
         "Demande de refinancement : Δln(Crédit SNF privées) → Δ(Refinancement BAM/Actif)."),
        ("cf_m3_vers_refinancement", "d_cf_m3", "d_ref_act",
         "Facteur autonome : Δ(CF/M3) → Δ(Refinancement BAM/Actif)."),
        ("aor_m3_vers_refinancement", "d_aor_m3", "d_ref_act",
         "Facteur autonome : Δ(AOR/M3) → Δ(Refinancement BAM/Actif)."),
    ]

    rows: list[dict[str, Any]] = []
    for rel_name, x_col, y_col, note in pairs:
        # 1) Tests de Granger contrôlés (HAC maxlags=6) pour p=3 et p=6
        granger_stats: dict[str, Any] = {}
        for p in [3, 6]:
            Xg = pd.DataFrame(
                {f"y_l{k}": work[y_col].shift(k) for k in range(1, p + 1)}
                | {f"x_l{k}": work[x_col].shift(k) for k in range(1, p + 1)}
                | {"d_ipc": work["d_ipc"]}
                | {c: work[c] for c in seas_cols}
            )
            hac_g, _, used_g = fit_hac(work[y_col], Xg, maxlags=6)
            rmat = np.zeros((p, len(hac_g.params)))
            wsum = np.zeros(len(hac_g.params))
            for idx_k, k in enumerate(range(1, p + 1)):
                loc = hac_g.params.index.get_loc(f"x_l{k}")
                rmat[idx_k, loc] = 1.0
                wsum[loc] = 1.0
            gf, gp = wald_f_test(hac_g, rmat)
            s_est, s_se, s_p, _, _ = linear_combo_stats(hac_g, wsum)
            granger_stats[f"granger_p{p}_n"] = int(hac_g.nobs)
            granger_stats[f"granger_p{p}_f"] = round(gf, 4)
            granger_stats[f"granger_p{p}_pval"] = round(gp, 4)
            granger_stats[f"granger_p{p}_sum_beta"] = round(s_est, 4)
            granger_stats[f"granger_p{p}_sum_se"] = round(s_se, 4)
            granger_stats[f"granger_p{p}_sum_pval"] = round(s_p, 4)

        # 2) Régression DL contrôlée k=0..6 (HAC maxlags=6)
        Xd = pd.DataFrame(
            {f"x_l{k}": work[x_col].shift(k) for k in range(7)}
            | {"d_ipc": work["d_ipc"]}
            | {c: work[c] for c in seas_cols}
        )
        hac_d, plain_d, used_d = fit_hac(work[y_col], Xd, maxlags=6)
        wsum = np.zeros(len(hac_d.params))
        for k in range(7):
            wsum[hac_d.params.index.get_loc(f"x_l{k}")] = 1.0
        sum_est, sum_se, sum_pval, sum_lo, sum_hi = linear_combo_stats(hac_d, wsum)
        bg_p, jb_p = diag_tests(plain_d, max_bg_lag=6)
        n = int(hac_d.nobs)

        row: dict[str, Any] = {
            "relation": rel_name,
            "variable_exp": x_col,
            "variable_dep": y_col,
            "date_debut": str(used_d.index.min().date()),
            "date_fin": str(used_d.index.max().date()),
            "n_dl": n,
            "sample_flag": sample_flag(n),
            **granger_stats,
            "dl_beta_0": round(float(hac_d.params["x_l0"]), 4),
            "dl_se_0": round(float(hac_d.bse["x_l0"]), 4),
            "dl_pval_0": round(float(hac_d.pvalues["x_l0"]), 4),
            "dl_cumul_0_6": round(sum_est, 4),
            "dl_cumul_se_hac": round(sum_se, 4),
            "dl_cumul_pval": round(sum_pval, 4),
            "dl_cumul_ci90_low": round(sum_lo, 4),
            "dl_cumul_ci90_high": round(sum_hi, 4),
            "dl_ctrl_ipc_beta": round(float(hac_d.params["d_ipc"]), 4),
            "dl_ctrl_ipc_pval": round(float(hac_d.pvalues["d_ipc"]), 4),
            "dl_r2_adj": round(float(hac_d.rsquared_adj), 4),
            "dl_bg_pval": round(bg_p, 4),
            "dl_jb_pval": round(jb_p, 4),
        }
        for k in range(7):
            row[f"dl_beta_{k}"] = round(float(hac_d.params[f"x_l{k}"]), 4)
            row[f"dl_se_{k}"] = round(float(hac_d.bse[f"x_l{k}"]), 4)
        row["note_methodo"] = f"{note} Contrôles : 11 dummies mensuelles + ΔIPC_long ; HAC maxlags=6 (use_t=True)."
        rows.append(row)

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "tab_17_eviction_granger.csv", index=False)
    print(f"[OK] tab_17_eviction_granger.csv ({len(out)} rows)")
    return out


def main() -> None:
    print("=== Sprint 1C (Passe 1) — Exécution de 10_econometrics_1c.py ===")
    data = load_datasets()
    t14 = build_tab14(data)
    print(f"[OK] tab_14_stationnarite_diagnostics.csv ({len(t14)} rows)")
    build_tab15b_ces_decomp(data["m"])
    t15 = build_tab15(data)
    t16 = build_tab16(data)
    t17 = build_tab17(data["m"])

    print("\n--- Résumé tab_14 (verdicts) ---")
    print(t14.groupby(["transformation", "verdict"]).size().to_string())

    print("\n--- Résumé tab_15 (E1 & E3) ---")
    cols15 = ["bloc", "variable_dep", "variable_exp", "variante", "n", "cumul_sum_beta", "cumul_se_hac", "cumul_pval", "r2_adj", "bg_pval", "sample_flag"]
    print(t15[cols15].to_string(index=False))

    print("\n--- Résumé tab_16 (horizons finaux M+6 / T+3) ---")
    fin = t16[t16["horizon_label"].isin(["M+6", "T+3"])]
    cols16 = ["etape", "modele", "variable_dep", "horizon_label", "n", "cumul_pb_pour_100pb", "se_hac_pb", "pval", "wald_asym_pval", "dummy_m2018_pb", "sample_flag"]
    print(fin[cols16].to_string(index=False))

    print("\n--- Résumé tab_17 (Granger & DL 0..6) ---")
    cols17 = ["relation", "n_dl", "granger_p3_pval", "granger_p6_pval", "dl_beta_0", "dl_pval_0", "dl_cumul_0_6", "dl_cumul_pval", "dl_r2_adj"]
    print(t17[cols17].to_string(index=False))


if __name__ == "__main__":
    main()
