"""
07_build_composites_1b.py
Construction des séries composites et dérivées documentées pour le Sprint 1B (Partie 1).

RÈGLE ABSOLUE :
  - Lecture seule stricte sur 02_clean/partie1_macro/
  - Toutes les sorties sont écrites exclusivement dans 04_outputs/partie1_macro/tables/
  - Zéro imputation sur MONIA, BDT 30A, interventions 2005-2007, rupture pre2018/m2018 et FALB CF 2016
    (colonne séparée `effet_cf_residu_calc_mdh` clairement flaguée pour 2016 uniquement).

Sorties :
  - 04_outputs/partie1_macro/tables/series_composites_mensuel_1b.csv
  - 04_outputs/partie1_macro/tables/series_composites_trimestriel_1b.csv
  - 04_outputs/partie1_macro/tables/series_composites_annuel_1b.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
OUT_TABLES = ROOT / "04_outputs" / "partie1_macro" / "tables"
OUT_TABLES.mkdir(parents=True, exist_ok=True)


def build_monthly(mon: pd.DataFrame, tm: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame(index=mon.index)
    df.index.name = "date"

    # IPC long composite (2000-01 -> 2026-11)
    #   2000-01..2017-12 : FMI IFS (ipc_ga_hist_mensuel_pct)
    #   2018-01..2026-08 : HCP Base 2017 calculé (ipc_ga_hcp_calc_pct) -> comble aussi les 2 NA BAM (2025-05/06)
    #   2026-09..2026-11 : BAM IPC (ipc_ga_pct)
    ipc_vals = []
    ipc_flags = []
    for d in df.index:
        if d <= "2017-12-31":
            v = mon.loc[d, "ipc_ga_hist_mensuel_pct"]
            ipc_vals.append(v)
            ipc_flags.append("IMF_IFS" if pd.notna(v) else "NA")
        elif d <= "2026-08-31":
            v = mon.loc[d, "ipc_ga_hcp_calc_pct"]
            ipc_vals.append(v)
            if pd.isna(v):
                ipc_flags.append("NA")
            elif d in ("2025-05-31", "2025-06-30"):
                ipc_flags.append("HCP_B2017_COMBLE_NA_BAM")
            else:
                ipc_flags.append("HCP_B2017_CALC")
        elif d <= "2026-11-30":
            v = mon.loc[d, "ipc_ga_pct"]
            ipc_vals.append(v)
            ipc_flags.append("BAM_IPC" if pd.notna(v) else "NA")
        else:
            ipc_vals.append(np.nan)
            ipc_flags.append("NA")

    df["ipc_ga_long_composite_pct"] = ipc_vals
    df["ipc_source_flag"] = ipc_flags

    # Colonnes taux de référence (hors bdt_30a_pct archivée)
    for col in [
        "taux_directeur_long_pct",
        "bdt_13s_pct",
        "bdt_52s_pct",
        "bdt_2a_pct",
        "bdt_5a_pct",
        "bdt_10a_pct",
    ]:
        df[col] = tm[col]

    # Taux réels ex-post mensuels
    df["td_reel_pct"] = df["taux_directeur_long_pct"] - df["ipc_ga_long_composite_pct"]
    df["bdt_10a_reel_pct"] = df["bdt_10a_pct"] - df["ipc_ga_long_composite_pct"]

    num_cols = [c for c in df.columns if c != "ipc_source_flag"]
    df[num_cols] = df[num_cols].round(4)
    out = OUT_TABLES / "series_composites_mensuel_1b.csv"
    df.to_csv(out, encoding="utf-8", na_rep="NA")
    print(f"[OK] {out.name}: shape={df.shape} | ipc non-NA={df['ipc_ga_long_composite_pct'].notna().sum()} | comble_BAM={(df['ipc_source_flag']=='HCP_B2017_COMBLE_NA_BAM').sum()}")
    return df


def build_quarterly(qt: pd.DataFrame, m_comp: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame(index=qt.index)
    df.index.name = "trimestre"
    df["date_fin_trimestre"] = qt["date_fin_trimestre"]

    # Moyenne trimestrielle exacte (3 mois complets requis)
    mc = m_comp.copy()
    mc["trimestre"] = mc.index.map(lambda s: f"{s[:4]}-Q{(int(s[5:7]) - 1) // 3 + 1}")
    ipc_q = mc.groupby("trimestre")["ipc_ga_long_composite_pct"].agg(["mean", "count"])
    df["ipc_ga_long_moy_trim_pct"] = ipc_q.loc[ipc_q["count"] == 3, "mean"]

    def regime(q: str) -> str:
        if q <= "2017-Q4":
            return "pre2018"
        if q == "2018-Q1":
            return "rupture_2018q1"
        return "m2018"

    df["regime_taux"] = [regime(q) for q in df.index]

    # Taux débiteur global réel ex-post (séparation stricte pre2018 vs m2018, zéro chaînage)
    df["taux_deb_global_pre2018_pct"] = qt["taux_deb_global_pre2018_pct"]
    df["taux_deb_global_m2018_pct"] = qt["taux_deb_global_m2018_pct"]
    df["taux_deb_global_reel_pre2018_pct"] = df["taux_deb_global_pre2018_pct"] - df["ipc_ga_long_moy_trim_pct"]
    df["taux_deb_global_reel_m2018_pct"] = df["taux_deb_global_m2018_pct"] - df["ipc_ga_long_moy_trim_pct"]

    num_cols = [c for c in df.columns if c not in ("date_fin_trimestre", "regime_taux")]
    df[num_cols] = df[num_cols].round(4)
    out = OUT_TABLES / "series_composites_trimestriel_1b.csv"
    df.to_csv(out, encoding="utf-8", na_rep="NA")
    print(f"[OK] {out.name}: shape={df.shape}")
    return df


def build_annual(ma: pd.DataFrame, falb: pd.DataFrame, m_comp: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame(index=ma.index)
    df.index.name = "annee"
    df["date"] = ma["date"]

    # PIB nominal long Base 2014 (WDI 2000-2013 rétropolé Base 2014, HCP B2014 2014-2025)
    df["pib_nominal_long_b2014_mdh"] = ma["pib_nominal_b2014_mdh"].combine_first(ma["pib_nominal_wdi_mdh"])

    # Dette du Trésor / PIB Base 2014 composite (2007-2025)
    df["dette_tresor_pct_pib_b2014_composite"] = np.where(
        ma["dette_tresor_totale_mdh"].notna() & ma["pib_nominal_wdi_mdh"].notna(),
        (ma["dette_tresor_totale_mdh"] / ma["pib_nominal_wdi_mdh"]) * 100.0,
        np.nan,
    )

    # Chaînage rétrospectif optionnel 2007-2013 pour FBCF nominale Base 2014
    ratio_fbcf_2014 = float(ma.loc[2014, "fbcf_nominal_b2014_mdh"] / ma.loc[2014, "fbcf_nominal_b2007_mdh"])
    fbcf_comp = []
    is_ret = []
    for yr in df.index:
        if pd.notna(ma.loc[yr, "fbcf_nominal_b2014_mdh"]):
            fbcf_comp.append(float(ma.loc[yr, "fbcf_nominal_b2014_mdh"]))
            is_ret.append(False)
        elif yr <= 2013 and pd.notna(ma.loc[yr, "fbcf_nominal_b2007_mdh"]):
            fbcf_comp.append(float(ma.loc[yr, "fbcf_nominal_b2007_mdh"]) * ratio_fbcf_2014)
            is_ret.append(True)
        else:
            fbcf_comp.append(np.nan)
            is_ret.append(pd.NA)
    df["fbcf_nominal_b2014_retropole_mdh"] = fbcf_comp
    df["is_retropole"] = is_ret

    # Chaînage rétrospectif optionnel VA non agricole (2008-2014 via Base 2007, 2015-2025 HCP B2014)
    va_na_comp = []
    is_ret_va = []
    for yr in df.index:
        if pd.notna(ma.loc[yr, "va_non_agricole_croiss_b2014_pct"]):
            va_na_comp.append(float(ma.loc[yr, "va_non_agricole_croiss_b2014_pct"]))
            is_ret_va.append(False)
        elif yr <= 2014 and pd.notna(ma.loc[yr, "va_non_agricole_croiss_b2007_pct"]):
            va_na_comp.append(float(ma.loc[yr, "va_non_agricole_croiss_b2007_pct"]))
            is_ret_va.append(True)
        else:
            va_na_comp.append(np.nan)
            is_ret_va.append(pd.NA)
    df["va_non_agricole_croiss_b2014_composite_pct"] = va_na_comp
    df["is_retropole_va_na"] = is_ret_va

    # Moyennes annuelles complètes (12 mois) depuis mensuel composite
    mc = m_comp.copy()
    mc["annee"] = mc.index.str[:4].astype(int)
    for src_col, dst_col in [
        ("ipc_ga_long_composite_pct", "ipc_ga_annuel_composite_pct"),
        ("taux_directeur_long_pct", "td_moy_annuel_pct"),
        ("td_reel_pct", "td_reel_moy_annuel_pct"),
        ("bdt_10a_reel_pct", "bdt_10a_reel_moy_annuel_pct"),
    ]:
        agg = mc.groupby("annee")[src_col].agg(["mean", "count"])
        df[dst_col] = agg.loc[agg["count"] == 12, "mean"]

    # FALB CF officiel (NA en 2016) vs colonne résidu séparée clairement flaguée pour 2016 uniquement
    df["effet_cf_officiel_mdh"] = falb["effet_circulation_fiduciaire_mdh"].reindex(df.index)
    res_cf = []
    is_cf_res = []
    for yr in df.index:
        if yr == 2016 and yr in falb.index:
            r = falb.loc[yr]
            val = float(r["delta_pslb_dec_dec_mdh"] - (r["effet_aor_mdh"] + r["effet_tresor_mdh"] + r["effet_autres_facteurs_mdh"]))
            res_cf.append(val)
            is_cf_res.append(True)
        elif yr in falb.index:
            res_cf.append(np.nan)
            is_cf_res.append(False)
        else:
            res_cf.append(np.nan)
            is_cf_res.append(pd.NA)
    df["effet_cf_residu_calc_mdh"] = res_cf
    df["is_cf_residu_calc"] = is_cf_res

    num_cols = [c for c in df.columns if c not in ("date", "is_retropole", "is_retropole_va_na", "is_cf_residu_calc")]
    df[num_cols] = df[num_cols].round(4)
    out = OUT_TABLES / "series_composites_annuel_1b.csv"
    df.to_csv(out, encoding="utf-8", na_rep="NA")
    print(f"[OK] {out.name}: shape={df.shape} | ratio_fbcf_2014={ratio_fbcf_2014:.6f} | cf_residu_2016={df.loc[2016,'effet_cf_residu_calc_mdh']:.1f} MDH")
    return df


def main() -> None:
    ma = pd.read_csv(CLEAN_DIR / "macro_annuel.csv", na_values=["NA"]).set_index("annee")
    qt = pd.read_csv(CLEAN_DIR / "macro_trimestriel.csv", na_values=["NA"]).set_index("trimestre")
    mon = pd.read_csv(CLEAN_DIR / "monetaire_mensuel.csv", na_values=["NA"]).set_index("date")
    tm = pd.read_csv(CLEAN_DIR / "taux_marches.csv", na_values=["NA"]).set_index("date")
    falb = pd.read_csv(CLEAN_DIR / "falb_annuel.csv", na_values=["NA"]).set_index("annee")

    m_comp = build_monthly(mon, tm)
    build_quarterly(qt, m_comp)
    build_annual(ma, falb, m_comp)
    print("All 3 Sprint 1B composite tables generated cleanly.")


if __name__ == "__main__":
    main()
