"""
08_analytics_1b.py
Calculs analytiques descriptifs, décompositions et grille des 3 scénarios 2026–2028 (Sprint 1B — Partie 1).

RÈGLE ABSOLUE :
  - Lecture seule stricte sur 02_clean/partie1_macro/
  - Toutes les sorties sont écrites dans 04_outputs/partie1_macro/tables/
  - Respect des garde-fous Sprint 1A-FINAL :
      * va_agricole_croiss_wdi_pct exclue du chaînage HCP
      * dette_publique_pct_pib_imf non utilisée dès 2007 (référence = dette_tresor_*)
      * colonnes archivées exclues (interventions_reprises_7j_moy_mdh,
        interventions_facilites_depots_24h_moy_mdh, bdt_30a_pct)

Sorties :
  - 04_outputs/partie1_macro/tables/tab_11_cycles_credit_epargne.csv
  - 04_outputs/partie1_macro/tables/tab_12_bam_liquidite_passthrough.csv
  - 04_outputs/partie1_macro/tables/tab_13_synthese_cyclique_scenarios.csv
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.tsa.filters.hp_filter import hpfilter

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
OUT_TABLES = ROOT / "04_outputs" / "partie1_macro" / "tables"
OUT_TABLES.mkdir(parents=True, exist_ok=True)


def compute_hp(series: pd.Series, lamb: float) -> tuple[pd.Series, pd.Series]:
    valid = series.dropna()
    cycle, trend = hpfilter(valid, lamb=lamb)
    return trend.reindex(series.index), cycle.reindex(series.index)


def safe_yoy(cur: float, prev: float) -> float:
    if pd.isna(cur) or pd.isna(prev) or prev <= 0:
        return np.nan
    return (cur / prev - 1.0) * 100.0


def build_tab11(ma: pd.DataFrame, qt: pd.DataFrame, mon: pd.DataFrame, a_comp: pd.DataFrame) -> pd.DataFrame:
    obj_cols = {
        "tresorerie": "credit_tresorerie_mdh",
        "equipement": "credit_equipement_mdh",
        "immobilier": "credit_immobilier_mdh",
        "conso": "credit_conso_mdh",
    }
    agt_cols = {
        "snf_privees": "credit_snf_privees_mdh",
        "snf_publiques": "credit_snf_publiques_mdh",
        "menages": "credit_menages_mdh",
        "asf": "credit_asf_mdh",
    }

    def enrich_mon_slice(d_cur: str, d_prev: str | None) -> dict:
        row: dict = {}
        r = mon.loc[d_cur]
        rp = mon.loc[d_prev] if (d_prev and d_prev in mon.index) else None
        ctot = r["credit_total_mdh"]
        dtot = r["depots_bancaires_total_mdh"]
        m3 = r["m3_mdh"]
        act = r["banques_total_actif_mdh"]

        row["credit_total_mdh"] = ctot
        row["ga_cred_total_pct"] = safe_yoy(ctot, rp["credit_total_mdh"]) if rp is not None else np.nan
        for k, col in obj_cols.items():
            row[f"part_cred_{k}_pct"] = (r[col] / ctot * 100.0) if (pd.notna(r[col]) and pd.notna(ctot) and ctot > 0) else np.nan
            row[f"ga_cred_{k}_pct"] = safe_yoy(r[col], rp[col]) if rp is not None else np.nan
        for k, col in agt_cols.items():
            row[f"part_cred_{k}_pct"] = (r[col] / ctot * 100.0) if (pd.notna(r[col]) and pd.notna(ctot) and ctot > 0) else np.nan
            row[f"ga_cred_{k}_pct"] = safe_yoy(r[col], rp[col]) if rp is not None else np.nan

        row["taux_ces_pct"] = r["taux_ces_pct"]
        row["var_ces_pb"] = (r["taux_ces_pct"] - rp["taux_ces_pct"]) * 100.0 if (rp is not None and pd.notna(r["taux_ces_pct"]) and pd.notna(rp["taux_ces_pct"])) else np.nan

        for k, col in [("dav", "depots_dav_mdh"), ("carnet", "depots_carnet_mdh"), ("dat", "depots_dat_mdh")]:
            row[f"part_{k}_pct"] = (r[col] / dtot * 100.0) if (pd.notna(r[col]) and pd.notna(dtot) and dtot > 0) else np.nan
        row["ltd_pct"] = (ctot / dtot * 100.0) if (pd.notna(ctot) and pd.notna(dtot) and dtot > 0) else np.nan

        om = r["opcvm_monetaires_encours_mdh"]
        oo = r["opcvm_obligations_encours_mdh"]
        row["opcvm_mon_pct_m3"] = (om / m3 * 100.0) if (pd.notna(om) and pd.notna(m3) and m3 > 0) else np.nan
        row["opcvm_oblig_pct_m3"] = (oo / m3 * 100.0) if (pd.notna(oo) and pd.notna(m3) and m3 > 0) else np.nan
        row["opcvm_mon_oblig_pct_m3"] = ((om + oo) / m3 * 100.0) if (pd.notna(om) and pd.notna(oo) and pd.notna(m3) and m3 > 0) else np.nan

        row["cnac_pct_m3"] = (r["cnac_mdh"] / m3 * 100.0) if (pd.notna(r["cnac_mdh"]) and pd.notna(m3) and m3 > 0) else np.nan
        row["bdt_banques_pct_actif"] = (r["banques_titres_ac_bdt_mdh"] / act * 100.0) if (pd.notna(r["banques_titres_ac_bdt_mdh"]) and pd.notna(act) and act > 0) else np.nan
        return row

    rows = []

    # 1. Annuel (2001-2025)
    ann_cp_series = {}
    for yr in range(2001, 2026):
        d_cur = f"{yr}-12-31"
        pib = float(a_comp.loc[yr, "pib_nominal_long_b2014_mdh"])
        ctot = float(mon.loc[d_cur, "credit_total_mdh"])
        ann_cp_series[yr] = ctot / pib * 100.0
    s_ann_cp = pd.Series(ann_cp_series)
    tr_ann, gap_ann = compute_hp(s_ann_cp, lamb=100)

    for yr in range(2001, 2026):
        d_cur = f"{yr}-12-31"
        d_prev = f"{yr-1}-12-31" if yr > 2001 else None
        pib = float(a_comp.loc[yr, "pib_nominal_long_b2014_mdh"])
        rec = {
            "frequence": "annuel",
            "periode": str(yr),
            "date_fin": d_cur,
            "pib_nominal_ref_mdh": pib,
            "credit_pib_pct": s_ann_cp.loc[yr],
            "credit_pib_trend_hp": tr_ann.loc[yr],
            "credit_pib_gap_hp_pt": gap_ann.loc[yr],
            "credit_pib_trend_hp_bale3": np.nan,
            "credit_pib_gap_hp_bale3_pt": np.nan,
            "taux_epargne_b2014_pct": ma.loc[yr, "taux_epargne_b2014_pct"],
            "taux_investissement_fbc_b2014_pct": ma.loc[yr, "taux_investissement_fbc_b2014_pct"],
            "ecart_epargne_inv_pct_pib": (ma.loc[yr, "taux_epargne_b2014_pct"] - ma.loc[yr, "taux_investissement_fbc_b2014_pct"]) if (pd.notna(ma.loc[yr, "taux_epargne_b2014_pct"]) and pd.notna(ma.loc[yr, "taux_investissement_fbc_b2014_pct"])) else np.nan,
            "dette_tresor_interieure_pct_pib": (ma.loc[yr, "dette_tresor_interieure_mdh"] / pib * 100.0) if (pd.notna(ma.loc[yr, "dette_tresor_interieure_mdh"]) and pd.notna(pib)) else np.nan,
        }
        rec.update(enrich_mon_slice(d_cur, d_prev))
        rows.append(rec)

    # 2. Trimestriel (2014-Q4 .. 2026-Q2 : PIB B2014 annualisé 4 trimestres glissants)
    pib_q4 = qt["pib_nominal_b2014_mdh"].rolling(4, min_periods=4).sum()
    q_list = [q for q in qt.index if "2014-Q4" <= q <= "2026-Q2" and pd.notna(pib_q4.loc[q])]
    q_cp_series = {}
    for q in q_list:
        d_cur = qt.loc[q, "date_fin_trimestre"]
        if d_cur in mon.index and pd.notna(mon.loc[d_cur, "credit_total_mdh"]):
            q_cp_series[q] = float(mon.loc[d_cur, "credit_total_mdh"]) / float(pib_q4.loc[q]) * 100.0
    s_q_cp = pd.Series(q_cp_series)
    tr_q1600, gap_q1600 = compute_hp(s_q_cp, lamb=1600)
    tr_q400k, gap_q400k = compute_hp(s_q_cp, lamb=400000)

    for q in s_q_cp.index:
        d_cur = qt.loc[q, "date_fin_trimestre"]
        yr_prev = int(q[:4]) - 1
        d_prev = f"{yr_prev}{d_cur[4:]}"
        rec = {
            "frequence": "trimestriel",
            "periode": q,
            "date_fin": d_cur,
            "pib_nominal_ref_mdh": float(pib_q4.loc[q]),
            "credit_pib_pct": s_q_cp.loc[q],
            "credit_pib_trend_hp": tr_q1600.loc[q],
            "credit_pib_gap_hp_pt": gap_q1600.loc[q],
            "credit_pib_trend_hp_bale3": tr_q400k.loc[q],
            "credit_pib_gap_hp_bale3_pt": gap_q400k.loc[q],
            "taux_epargne_b2014_pct": qt.loc[q, "taux_epargne_b2014_pct"],
            "taux_investissement_fbc_b2014_pct": np.nan,
            "ecart_epargne_inv_pct_pib": qt.loc[q, "capacite_besoin_fin_b2014_pct_pib"],
            "dette_tresor_interieure_pct_pib": (qt.loc[q, "dette_tresor_interieure_mdh"] / float(pib_q4.loc[q]) * 100.0) if pd.notna(qt.loc[q, "dette_tresor_interieure_mdh"]) else np.nan,
        }
        rec.update(enrich_mon_slice(d_cur, d_prev))
        rows.append(rec)

    # 3. Dernier mois observé (2026-10)
    last_m = mon.dropna(subset=["credit_total_mdh"]).index[-1]
    prev_m = f"{int(last_m[:4]) - 1}{last_m[4:]}"
    rec_m = {
        "frequence": "dernier_mensuel",
        "periode": last_m[:7],
        "date_fin": last_m,
        "pib_nominal_ref_mdh": np.nan,
        "credit_pib_pct": np.nan,
        "credit_pib_trend_hp": np.nan,
        "credit_pib_gap_hp_pt": np.nan,
        "credit_pib_trend_hp_bale3": np.nan,
        "credit_pib_gap_hp_bale3_pt": np.nan,
        "taux_epargne_b2014_pct": np.nan,
        "taux_investissement_fbc_b2014_pct": np.nan,
        "ecart_epargne_inv_pct_pib": np.nan,
        "dette_tresor_interieure_pct_pib": np.nan,
    }
    rec_m.update(enrich_mon_slice(last_m, prev_m))
    rows.append(rec_m)

    df = pd.DataFrame(rows)
    num_cols = [c for c in df.columns if c not in ("frequence", "periode", "date_fin")]
    df[num_cols] = df[num_cols].round(4)
    out = OUT_TABLES / "tab_11_cycles_credit_epargne.csv"
    df.to_csv(out, index=False, encoding="utf-8", na_rep="NA")
    print(f"[OK] {out.name}: shape={df.shape} | ann gap2025={df.loc[df['periode']=='2025','credit_pib_gap_hp_pt'].iloc[0]:+.2f} pt")
    return df


def build_tab12(
    ma: pd.DataFrame,
    qt: pd.DataFrame,
    mon: pd.DataFrame,
    tm: pd.DataFrame,
    falb: pd.DataFrame,
    m_comp: pd.DataFrame,
    q_comp: pd.DataFrame,
    a_comp: pd.DataFrame,
) -> pd.DataFrame:
    rows = []

    # 1. Annuel (2001-2026) — sans colonnes archivées (reprises_7j, facilites_24h, bdt_30a)
    tm_y = tm.copy()
    tm_y["yr"] = tm_y.index.str[:4].astype(int)
    mc_y = m_comp.copy()
    mc_y["yr"] = mc_y.index.str[:4].astype(int)

    for yr in range(2001, 2027):
        sub_tm = tm_y[tm_y["yr"] == yr]
        sub_mc = mc_y[mc_y["yr"] == yr]
        td = sub_tm["taux_directeur_long_pct"].mean()
        td_r = sub_mc["td_reel_pct"].mean() if sub_mc["td_reel_pct"].notna().any() else np.nan
        # CF/M3 fin d'année (ou dernier mois 2026-10)
        d_cf = f"{yr}-12-31" if (f"{yr}-12-31" in mon.index and pd.notna(mon.loc[f"{yr}-12-31", "m3_mdh"])) else mon.loc[mon.index.str.startswith(str(yr))].dropna(subset=["m3_mdh"]).index[-1]
        cf_m3 = float(mon.loc[d_cf, "circulation_fiduciaire_mdh"] / mon.loc[d_cf, "m3_mdh"] * 100.0)

        iv_tot = sub_tm["interventions_bam_total_moy_mdh"].mean()
        av7 = sub_tm["interventions_avances_7j_moy_mdh"].mean()
        plt = sub_tm["interventions_pensions_lt_moy_mdh"].mean()
        pglt = sub_tm["interventions_prets_garantis_lt_moy_mdh"].mean()

        p_10_52 = ((sub_tm["bdt_10a_pct"] - sub_tm["bdt_52s_pct"]) * 100.0).mean()
        p_5_13 = ((sub_tm["bdt_5a_pct"] - sub_tm["bdt_13s_pct"]) * 100.0).mean()

        fb = falb.loc[yr] if yr in falb.index else None
        note = "CF 2016 officiel NA (coquille PDF BAM p.272) ; colonne résidu séparée" if yr == 2016 else ""
        if yr == 2026:
            note = "Année partielle selon disponibilité mensuelle (CF/M3 à fin oct. 2026)"

        rec = {
            "frequence": "annuel",
            "periode": str(yr),
            "date_fin": d_cf if yr == 2026 else f"{yr}-12-31",
            "regime_taux": "annuel",
            "td_moy_pct": td,
            "td_reel_moy_pct": td_r,
            "taux_deb_global_reel_pct": np.nan,
            "cf_pct_m3": cf_m3,
            "besoin_liquidite_moy_mdh": fb["besoin_liquidite_moy_mdh"] if fb is not None else np.nan,
            "pslb_moy_mdh": fb["pslb_moy_mdh"] if fb is not None else np.nan,
            "reserves_obligatoires_moy_mdh": fb["reserves_obligatoires_moy_mdh"] if fb is not None else np.nan,
            "effet_circulation_fiduciaire_mdh": fb["effet_circulation_fiduciaire_mdh"] if fb is not None else np.nan,
            "effet_cf_residu_calc_mdh": a_comp.loc[yr, "effet_cf_residu_calc_mdh"] if yr in a_comp.index else np.nan,
            "effet_aor_mdh": fb["effet_aor_mdh"] if fb is not None else np.nan,
            "effet_tresor_mdh": fb["effet_tresor_mdh"] if fb is not None else np.nan,
            "effet_autres_facteurs_mdh": fb["effet_autres_facteurs_mdh"] if fb is not None else np.nan,
            "interventions_bam_moy_mdh": fb["interventions_bam_moy_mdh"] if fb is not None else np.nan,
            "avances_7j_moy_mdh": av7,
            "pensions_lt_moy_mdh": plt,
            "prets_garantis_lt_moy_mdh": pglt,
            "part_avances_7j_pct": (av7 / iv_tot * 100.0) if (pd.notna(iv_tot) and iv_tot > 0) else np.nan,
            "part_pensions_lt_pct": (plt / iv_tot * 100.0) if (pd.notna(iv_tot) and iv_tot > 0) else np.nan,
            "part_prets_garantis_lt_pct": (pglt / iv_tot * 100.0) if (pd.notna(iv_tot) and iv_tot > 0) else np.nan,
            "pente_10a_52s_pb": p_10_52,
            "pente_5a_13s_pb": p_5_13,
            "bdt_adj_propose_mdh": ma.loc[yr, "bdt_adj_propose_annuel_mdh"],
            "bdt_adj_adjuge_mdh": ma.loc[yr, "bdt_adj_levees_brutes_annuel_mdh"],
            "bdt_adj_taux_couverture_x": ma.loc[yr, "bdt_adj_taux_couverture_annuel_x"],
            "spread_tmp_td_pb": ((sub_tm["tmp_interbancaire_moy_pct"] - sub_tm["taux_directeur_long_pct"]) * 100.0).mean(),
            "spread_monia_td_pb": ((sub_tm["monia_moy_pct"] - sub_tm["taux_directeur_long_pct"]) * 100.0).mean(),
            "spread_bdt52s_td_pb": ((sub_tm["bdt_52s_pct"] - sub_tm["taux_directeur_long_pct"]) * 100.0).mean(),
            "spread_dat6m_td_pb": ((sub_tm["taux_dat_6m_pct"] - sub_tm["taux_directeur_long_pct"]) * 100.0).mean(),
            "spread_dat12m_td_pb": ((sub_tm["taux_dat_12m_pct"] - sub_tm["taux_directeur_long_pct"]) * 100.0).mean(),
            "spread_carnet_td_pb": ((sub_tm["taux_carnet_pct"] - sub_tm["taux_directeur_long_pct"]) * 100.0).mean(),
            "note_methodo": note,
        }
        rows.append(rec)

    # 2. Trimestriel (2010-Q1 .. 2026-Q3) — pass-through taux débiteurs par régime strict
    tm_q = tm.copy()
    tm_q["q"] = tm_q.index.map(lambda s: f"{s[:4]}-Q{(int(s[5:7]) - 1) // 3 + 1}")
    tm_qm = tm_q.groupby("q").mean(numeric_only=True)

    for q in qt.loc["2010-Q1":"2026-Q3"].index:
        reg = q_comp.loc[q, "regime_taux"]
        td = tm_qm.loc[q, "taux_directeur_long_pct"]
        td_r = td - q_comp.loc[q, "ipc_ga_long_moy_trim_pct"] if pd.notna(q_comp.loc[q, "ipc_ga_long_moy_trim_pct"]) else np.nan
        tdb_r = q_comp.loc[q, "taux_deb_global_reel_pre2018_pct"] if reg == "pre2018" else (q_comp.loc[q, "taux_deb_global_reel_m2018_pct"] if reg == "m2018" else np.nan)

        rec = {
            "frequence": "trimestriel",
            "periode": q,
            "date_fin": qt.loc[q, "date_fin_trimestre"],
            "regime_taux": reg,
            "td_moy_pct": td,
            "td_reel_moy_pct": td_r,
            "taux_deb_global_reel_pct": tdb_r,
            "pente_10a_52s_pb": (tm_qm.loc[q, "bdt_10a_pct"] - tm_qm.loc[q, "bdt_52s_pct"]) * 100.0,
            "pente_5a_13s_pb": (tm_qm.loc[q, "bdt_5a_pct"] - tm_qm.loc[q, "bdt_13s_pct"]) * 100.0,
            "spread_tmp_td_pb": (tm_qm.loc[q, "tmp_interbancaire_moy_pct"] - td) * 100.0,
            "spread_monia_td_pb": (tm_qm.loc[q, "monia_moy_pct"] - td) * 100.0,
            "spread_bdt52s_td_pb": (tm_qm.loc[q, "bdt_52s_pct"] - td) * 100.0,
            "spread_dat6m_td_pb": (tm_qm.loc[q, "taux_dat_6m_pct"] - td) * 100.0,
            "spread_dat12m_td_pb": (tm_qm.loc[q, "taux_dat_12m_pct"] - td) * 100.0,
            "spread_carnet_td_pb": (tm_qm.loc[q, "taux_carnet_pct"] - td) * 100.0,
        }
        if reg == "pre2018":
            for k in ["global", "tresorerie", "equipement", "immobilier", "conso"]:
                v = qt.loc[q, f"taux_deb_{k}_pre2018_pct"]
                rec[f"spread_deb_{k}_td_pb"] = (v - td) * 100.0 if pd.notna(v) else np.nan
            for k in ["particuliers", "enf", "ge", "tpme"]:
                rec[f"spread_deb_{k}_td_pb"] = np.nan
            rec["note_methodo"] = "Enquête BAM pré-réforme 2018 (non chaînable avec m2018)"
        elif reg == "m2018":
            for k in ["global", "tresorerie", "equipement", "immobilier", "conso", "particuliers", "enf", "ge", "tpme"]:
                v = qt.loc[q, f"taux_deb_{k}_m2018_pct"]
                rec[f"spread_deb_{k}_td_pb"] = (v - td) * 100.0 if pd.notna(v) else np.nan
            rec["note_methodo"] = "Enquête BAM réforme 2018 ; note T21 : ENF inclut EEP publiques, tandis que GE et TPME couvrent uniquement ENF privées"
        else:
            for k in ["global", "tresorerie", "equipement", "immobilier", "conso", "particuliers", "enf", "ge", "tpme"]:
                rec[f"spread_deb_{k}_td_pb"] = np.nan
            rec["note_methodo"] = "Rupture méthodologique 2018-Q1 (NA non imputé)"
        rows.append(rec)

    df = pd.DataFrame(rows)
    str_cols = {"frequence", "periode", "date_fin", "regime_taux", "note_methodo"}
    num_cols = [c for c in df.columns if c not in str_cols]
    df[num_cols] = df[num_cols].round(3)
    out = OUT_TABLES / "tab_12_bam_liquidite_passthrough.csv"
    df.to_csv(out, index=False, encoding="utf-8", na_rep="NA")
    print(f"[OK] {out.name}: shape={df.shape}")
    return df


def build_tab13(
    ma: pd.DataFrame,
    qt: pd.DataFrame,
    mon: pd.DataFrame,
    tm: pd.DataFrame,
    falb: pd.DataFrame,
    proj: pd.DataFrame,
    tab11: pd.DataFrame,
    tab12: pd.DataFrame,
    m_comp: pd.DataFrame,
    a_comp: pd.DataFrame,
) -> pd.DataFrame:
    rows = []

    def add_pos(var: str, d_last: str, v_last: float, s_hist: pd.Series, unit: str, note: str) -> None:
        vh = s_hist.dropna()
        mean_h = float(vh.mean()) if len(vh) else np.nan
        med_h = float(vh.median()) if len(vh) else np.nan
        rows.append({
            "bloc": "positionnement_fin_2026",
            "scenario": "Observe",
            "annee": d_last[:4],
            "variable": var,
            "derniere_date": d_last,
            "valeur": round(float(v_last), 3) if pd.notna(v_last) else np.nan,
            "moy_hist_2014_2025": round(mean_h, 3) if pd.notna(mean_h) else np.nan,
            "med_hist_2014_2025": round(med_h, 3) if pd.notna(med_h) else np.nan,
            "ecart_vs_moy_hist": round(float(v_last - mean_h), 3) if (pd.notna(v_last) and pd.notna(mean_h)) else np.nan,
            "unite": unit,
            "ref_bam": np.nan,
            "ref_hcp": np.nan,
            "ref_mef": np.nan,
            "hypotheses_detail": note,
        })

    # Moyennes historiques 2014-2025
    t11_ann = tab11[tab11["frequence"] == "annuel"].set_index(tab11.loc[tab11["frequence"] == "annuel", "periode"].astype(int))
    t11_last_m = tab11[tab11["frequence"] == "dernier_mensuel"].iloc[0]
    t12_ann = tab12[tab12["frequence"] == "annuel"].set_index(tab12.loc[tab12["frequence"] == "annuel", "periode"].astype(int))

    # Derniers points mensuels observés
    d_m = mon.dropna(subset=["credit_total_mdh"]).index[-1]
    d_tm_iv = tm.dropna(subset=["interventions_bam_total_moy_mdh"]).index[-1]
    d_bdt = tm.dropna(subset=["bdt_10a_pct"]).index[-1]
    d_dat = tm.dropna(subset=["taux_dat_12m_pct"]).index[-1]
    d_ipc = m_comp.dropna(subset=["ipc_ga_long_composite_pct"]).index[-1]
    d_td = tm.dropna(subset=["taux_directeur_long_pct"]).index[-1]
    d_tdb = qt.dropna(subset=["taux_deb_global_m2018_pct"]).index[-1]

    add_pos("pib_reel_croiss_pct", "2025-12-31", ma.loc[2025, "pib_reel_croiss_b2014_pct"], ma.loc[2015:2025, "pib_reel_croiss_b2014_pct"], "%", "HCP Base 2014 (hist. 2015-2025)")
    add_pos("va_non_agricole_croiss_pct", "2025-12-31", ma.loc[2025, "va_non_agricole_croiss_b2014_pct"], ma.loc[2015:2025, "va_non_agricole_croiss_b2014_pct"], "%", "HCP Base 2014 (hist. 2015-2025)")
    add_pos("inflation_ipc_ga_pct", d_ipc, m_comp.loc[d_ipc, "ipc_ga_long_composite_pct"], a_comp.loc[2014:2025, "ipc_ga_annuel_composite_pct"], "%", "IPC composite fin nov. 2026 vs moy. 2014-2025")
    add_pos("taux_directeur_pct", d_td, tm.loc[d_td, "taux_directeur_long_pct"], a_comp.loc[2014:2025, "td_moy_annuel_pct"], "%", "BAM officiel")
    add_pos("taux_directeur_reel_pct", d_ipc, m_comp.loc[d_ipc, "td_reel_pct"], a_comp.loc[2014:2025, "td_reel_moy_annuel_pct"], "%", "Ex-post (TD − IPC composite)")
    add_pos("bdt_10a_pct", d_bdt, tm.loc[d_bdt, "bdt_10a_pct"], tm.loc["2014-01-31":"2025-12-31", "bdt_10a_pct"], "%", "Courbe secondaire BAM fin de mois")
    add_pos("pente_bdt_10a_52s_pb", d_bdt, (tm.loc[d_bdt, "bdt_10a_pct"] - tm.loc[d_bdt, "bdt_52s_pct"]) * 100.0, t12_ann.loc[2014:2025, "pente_10a_52s_pb"], "pb", "BDT 10A − 52s")
    add_pos("taux_dat_12m_pct", d_dat, tm.loc[d_dat, "taux_dat_12m_pct"], tm.loc["2014-01-31":"2025-12-31", "taux_dat_12m_pct"], "%", "Coût dépôts à terme 12M (BAM)")
    add_pos("taux_deb_global_m2018_pct", d_tdb, qt.loc[d_tdb, "taux_deb_global_m2018_pct"], qt.loc["2018-Q2":"2025-Q4", "taux_deb_global_m2018_pct"], "%", "Enquête BAM m2018 (hist. 2018-Q2..2025-Q4)")
    add_pos("credit_pib_pct", "2025-12-31", t11_ann.loc[2025, "credit_pib_pct"], t11_ann.loc[2014:2025, "credit_pib_pct"], "% PIB", "Crédit total déc. / PIB WDI B2014")
    add_pos("credit_pib_gap_hp_pt", "2025-12-31", t11_ann.loc[2025, "credit_pib_gap_hp_pt"], t11_ann.loc[2014:2025, "credit_pib_gap_hp_pt"], "pt PIB", "Filtre HP annuel lambda=100")
    add_pos("ga_credit_total_pct", d_m, t11_last_m["ga_cred_total_pct"], t11_ann.loc[2014:2025, "ga_cred_total_pct"], "%", "Glissement annuel fin oct. 2026")
    add_pos("taux_ces_pct", d_m, mon.loc[d_m, "taux_ces_pct"], t11_ann.loc[2014:2025, "taux_ces_pct"], "%", "CES / Crédit total (BAM T12)")
    add_pos("ltd_pct", d_m, t11_last_m["ltd_pct"], t11_ann.loc[2014:2025, "ltd_pct"], "%", "Crédit total / Dépôts bancaires totaux")
    add_pos("opcvm_mon_oblig_pct_m3", d_m, t11_last_m["opcvm_mon_oblig_pct_m3"], t11_ann.loc[2014:2025, "opcvm_mon_oblig_pct_m3"], "% M3", "Concurrence épargne BAM T05+T26")
    add_pos("bdt_banques_pct_actif", d_m, t11_last_m["bdt_banques_pct_actif"], t11_ann.loc[2014:2025, "bdt_banques_pct_actif"], "% actif", "Éviction souveraine bilan banques")
    add_pos("interventions_bam_moy_mmdh", d_tm_iv, tm.loc[d_tm_iv, "interventions_bam_total_moy_mdh"] / 1000.0, t12_ann.loc[2014:2025, "interventions_bam_moy_mdh"] / 1000.0, "MMDH", "Moy. mensuelle déc. 2026 vs FALB 2014-2025")
    add_pos("besoin_liquidite_moy_mmdh", "2025-12-31", falb.loc[2025, "besoin_liquidite_moy_mdh"] / 1000.0, falb.loc[2014:2025, "besoin_liquidite_moy_mdh"] / 1000.0, "MMDH", "FALB officiel (négatif = déficit)")
    add_pos("dette_tresor_pct_pib", "2025-12-31", ma.loc[2025, "dette_tresor_pct_pib_b2014"], ma.loc[2014:2025, "dette_tresor_pct_pib_b2014"], "% PIB", "DTFE/BAM sur PIB Base 2014")
    add_pos("solde_budgetaire_pct_pib", "2025-12-31", ma.loc[2025, "solde_budgetaire_pct_pib"], ma.loc[2014:2025, "solde_budgetaire_pct_pib"], "% PIB", "BAM/HCP/MEF (négatif = déficit)")

    # Helper pour lire projections_officielles.csv
    def get_proj(inst: str, yr: int, ind: str) -> float:
        sub = proj[(proj["institution"] == inst) & (proj["annee_projection"] == yr) & (proj["indicateur"] == ind)]
        return float(sub["valeur"].iloc[0]) if len(sub) else np.nan

    # Grille quantifiée des 3 scénarios 2026-2028 (6 entrées Partie 4)
    # Ancrage explicite du Central sur BAM RPM T4 2026, HCP BEE 2027 et MEF PLF 2027
    # Réalisé oct-nov 2026 besoin liquidité : -136,2 MMDH (BAM RPM T4 2026 p.31)
    # Dernier taux CES oct 2026 : ~8,02% ; dernier taux directeur déc 2026 : 2,25%
    scenarios = {
        "Central": {
            "pib_non_agricole_croiss_pct": {2026: 2.7, 2027: 4.4, 2028: 4.5},
            "inflation_ipc_pct": {2026: 0.7, 2027: 2.0, 2028: 1.4},
            "taux_directeur_eop_pct": {2026: 2.25, 2027: 2.25, 2028: 2.25},
            "besoin_liquidite_moy_bam_mmdh": {2026: -136.2, 2027: -145.0, 2028: -155.0},
            "credit_snf_croiss_pct": {2026: 10.0, 2027: 6.7, 2028: 6.7},
            "taux_ces_pct": {2026: 8.1, 2027: 7.9, 2028: 7.7},
        },
        "Haussier": {
            "pib_non_agricole_croiss_pct": {2026: 4.2, 2027: 5.0, 2028: 5.2},
            "inflation_ipc_pct": {2026: 0.7, 2027: 1.7, 2028: 1.5},
            "taux_directeur_eop_pct": {2026: 2.25, 2027: 2.00, 2028: 2.00},
            "besoin_liquidite_moy_bam_mmdh": {2026: -130.0, 2027: -125.0, 2028: -120.0},
            "credit_snf_croiss_pct": {2026: 11.0, 2027: 8.5, 2028: 8.2},
            "taux_ces_pct": {2026: 7.9, 2027: 7.4, 2028: 7.0},
        },
        "Baissier": {
            "pib_non_agricole_croiss_pct": {2026: 2.3, 2027: 2.8, 2028: 3.1},
            "inflation_ipc_pct": {2026: 0.8, 2027: 3.2, 2028: 2.6},
            "taux_directeur_eop_pct": {2026: 2.25, 2027: 2.75, 2028: 2.75},
            "besoin_liquidite_moy_bam_mmdh": {2026: -142.0, 2027: -170.0, 2028: -190.0},
            "credit_snf_croiss_pct": {2026: 8.5, 2027: 4.2, 2028: 4.5},
            "taux_ces_pct": {2026: 8.4, 2027: 9.0, 2028: 9.3},
        },
    }
    var_meta = {
        "pib_non_agricole_croiss_pct": ("%", "pib_non_agricole_croiss", "Central = BAM RPM T4 2026 ; Haussier = dynamique invest. MEF/CAN-CM2030 ; Baissier = ralentissement ext./budget"),
        "inflation_ipc_pct": ("%", "inflation_ipc", "2026 ancré sur réalisé 11M (0,65 %) + estimation déc. 2026 (Central/Haussier 0,7 %, Baissier 0,8 %) ; divergence des chocs sur 2027–2028 (Central = BAM RPM T4 2026)"),
        "taux_directeur_eop_pct": ("%", None, "Central = statu quo 2,25% (réel ~0,25-0,85%) ; Haussier = -25 pb accommodant ; Baissier = +50 pb anti-inflation"),
        "besoin_liquidite_moy_bam_mmdh": ("MMDH", None, "2026 Central = réalisé oct-nov 2026 BAM RPM T4 p.31 (-136,2 MMDH) ; dérive CF vs AOR selon scénario"),
        "credit_snf_croiss_pct": ("%", "credit_snf_croiss", "Crédit au secteur non financier (SNF + ménages, hors ASF — les ASF représentent 18,0 % du crédit total en oct. 2026) ; Central = BAM RPM T4 2026 (10,0% / 6,7% / 6,7%)"),
        "taux_ces_pct": ("%", None, "Ancré sur oct. 2026 (~8,02% BAM T12) ; baisse cyclique Haussier (-100 pb sur 2 ans) vs stress Baissier (+130 pb)"),
    }

    for scen in ("Central", "Haussier", "Baissier"):
        for var, (unit, proj_key, hyp) in var_meta.items():
            for yr in (2026, 2027, 2028):
                rows.append({
                    "bloc": "scenarios_2026_2028",
                    "scenario": scen,
                    "annee": str(yr),
                    "variable": var,
                    "derniere_date": f"{yr}-12-31",
                    "valeur": scenarios[scen][var][yr],
                    "moy_hist_2014_2025": np.nan,
                    "med_hist_2014_2025": np.nan,
                    "ecart_vs_moy_hist": np.nan,
                    "unite": unit,
                    "ref_bam": get_proj("BAM", yr, proj_key) if proj_key else np.nan,
                    "ref_hcp": get_proj("HCP", yr, proj_key) if proj_key else np.nan,
                    "ref_mef": get_proj("MEF", yr, proj_key) if proj_key else np.nan,
                    "hypotheses_detail": hyp,
                })

    df = pd.DataFrame(rows)
    out = OUT_TABLES / "tab_13_synthese_cyclique_scenarios.csv"
    df.to_csv(out, index=False, encoding="utf-8", na_rep="NA")
    print(f"[OK] {out.name}: shape={df.shape}")
    return df


def main() -> None:
    ma = pd.read_csv(CLEAN_DIR / "macro_annuel.csv", na_values=["NA"]).set_index("annee")
    qt = pd.read_csv(CLEAN_DIR / "macro_trimestriel.csv", na_values=["NA"]).set_index("trimestre")
    mon = pd.read_csv(CLEAN_DIR / "monetaire_mensuel.csv", na_values=["NA"]).set_index("date")
    tm = pd.read_csv(CLEAN_DIR / "taux_marches.csv", na_values=["NA"]).set_index("date")
    falb = pd.read_csv(CLEAN_DIR / "falb_annuel.csv", na_values=["NA"]).set_index("annee")
    proj = pd.read_csv(CLEAN_DIR / "projections_officielles.csv", na_values=["NA"])

    m_comp = pd.read_csv(OUT_TABLES / "series_composites_mensuel_1b.csv", na_values=["NA"]).set_index("date")
    q_comp = pd.read_csv(OUT_TABLES / "series_composites_trimestriel_1b.csv", na_values=["NA"]).set_index("trimestre")
    a_comp = pd.read_csv(OUT_TABLES / "series_composites_annuel_1b.csv", na_values=["NA"]).set_index("annee")

    t11 = build_tab11(ma, qt, mon, a_comp)
    t12 = build_tab12(ma, qt, mon, tm, falb, m_comp, q_comp, a_comp)
    build_tab13(ma, qt, mon, tm, falb, proj, t11, t12, m_comp, a_comp)
    print("All 3 Sprint 1B analytical tables generated cleanly.")


if __name__ == "__main__":
    main()
