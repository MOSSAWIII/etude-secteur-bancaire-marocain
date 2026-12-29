"""
15_analysis_1d.py
Sprint 1D-2 — Tables de synthèse analytique (tab_19 à tab_23) à partir des
8 tables propres de 02_clean/partie1_enrichissement/ (commit ee5915b).

RÈGLES STRICTES :
  - Lecture seule absolue sur 02_clean/ (1A et 1D) et sur les livrables 1A–1C
    (tab_11..tab_18, tab_15b, G1..G13).
  - Toutes les sorties sont écrites exclusivement dans 04_outputs/partie1_macro/tables/.
  - Séparation stricte des périmètres (BAM valeur marché vs DTFE nominal BDT ;
    Services/Autres T15 explicitement signalé ; annee_ref exacte en benchmark ;
    EEP 2026–2028 non additionnée aux programmes sectoriels individuels).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DIR_1A = ROOT / "02_clean" / "partie1_macro"
DIR_1D = ROOT / "02_clean" / "partie1_enrichissement"
OUT_TAB = ROOT / "04_outputs" / "partie1_macro" / "tables"
OUT_TAB.mkdir(parents=True, exist_ok=True)


def build_tab19() -> pd.DataFrame:
    """tab_19_ces_risque_net_1d.csv : dynamique CES par segment & risque net non provisionné."""
    t1 = pd.read_csv(DIR_1D / "01_ces_ventilation_couverture.csv").sort_values("annee").copy()
    mon = pd.read_csv(DIR_1A / "monetaire_mensuel.csv", parse_dates=["date"])
    mon_dec = mon[mon["date"].dt.month == 12].copy()
    mon_dec["annee"] = mon_dec["date"].dt.year
    cred_dec = mon_dec.set_index("annee")["credit_total_mdh"].to_dict()

    t1["credit_total_dec_mdh"] = t1["annee"].map(cred_dec)
    t1["risque_net_non_provisionne_mdh"] = t1["encours_ces_mdh"] - t1["provisions_ces_mdh"]
    t1["risque_net_non_provisionne_mmdh"] = (t1["risque_net_non_provisionne_mdh"] / 1000.0).round(3)
    t1["risque_net_pct_credit_total"] = (
        t1["risque_net_non_provisionne_mdh"] / t1["credit_total_dec_mdh"] * 100.0
    ).round(4)
    t1["ecart_enf_minus_menages_pt"] = (t1["taux_ces_entreprises_pct"] - t1["taux_ces_menages_pct"]).round(2)
    t1["ecart_cov_enf_minus_menages_pt"] = (
        t1["taux_couverture_entreprises_pct"] - t1["taux_couverture_menages_pct"]
    ).round(2)
    t1["var_encours_ces_ga_pct"] = (t1["encours_ces_mdh"].pct_change(1) * 100.0).round(2)
    t1["var_risque_net_ga_pct"] = (t1["risque_net_non_provisionne_mdh"].pct_change(1) * 100.0).round(2)
    t1["var_taux_ces_global_pb"] = (t1["taux_ces_global_pct"].diff(1) * 100.0).round(1)

    cols = [
        "annee", "taux_ces_global_pct", "taux_ces_entreprises_pct", "taux_ces_menages_pct",
        "ecart_enf_minus_menages_pt", "taux_couverture_provisions_global_pct",
        "taux_couverture_entreprises_pct", "taux_couverture_menages_pct",
        "ecart_cov_enf_minus_menages_pt", "encours_ces_mdh", "provisions_ces_mdh",
        "risque_net_non_provisionne_mdh", "risque_net_non_provisionne_mmdh",
        "credit_total_dec_mdh", "risque_net_pct_credit_total",
        "var_encours_ces_ga_pct", "var_risque_net_ga_pct", "var_taux_ces_global_pb",
        "source_id",
    ]
    out = t1[cols]
    out.to_csv(OUT_TAB / "tab_19_ces_risque_net_1d.csv", index=False)
    return out


def build_tab20() -> pd.DataFrame:
    """tab_20_secteurs_participatif_1d.csv : branches productives T15 + finance participative T04."""
    t2 = pd.read_csv(DIR_1D / "02_credit_par_secteur.csv")
    q26 = t2[t2["date"] == "2026-09-30"].copy().set_index("secteur")
    q19 = t2[t2["date"] == "2019-12-31"].copy().set_index("secteur")

    tot_prod_26 = float(q26.loc[~q26.index.isin(["Total", "Services/Autres"]), "encours_mdh"].sum())
    n_years = (pd.Timestamp("2026-09-30") - pd.Timestamp("2019-12-31")).days / 365.25

    recs: list[dict[str, Any]] = []
    for sec in q26.index:
        e26 = float(q26.loc[sec, "encours_mdh"])
        e19 = float(q19.loc[sec, "encours_mdh"])
        part_tot = float(q26.loc[sec, "part_pct"])
        ga = float(q26.loc[sec, "croiss_ga_pct"]) if pd.notna(q26.loc[sec, "croiss_ga_pct"]) else np.nan
        cagr = ((e26 / e19) ** (1.0 / n_years) - 1.0) * 100.0 if e19 > 0 else np.nan
        part_prod = (e26 / tot_prod_26 * 100.0) if sec not in ("Total", "Services/Autres") else np.nan
        note = ""
        if sec == "Services/Autres":
            note = "Englobe ménages (Particuliers & MRE), ASF (activités financières), administrations locales et autres sections."
        elif sec == "Total":
            note = "Crédit bancaire total BAM T15 (inclut Services/Autres)."
        else:
            note = "Branche productive hors Services/Autres (ménages & ASF exclus)."

        recs.append({
            "bloc": "branches_2026Q3",
            "date": "2026-09-30",
            "label": sec,
            "encours_mdh": round(e26, 2),
            "encours_ref_2019_mdh": round(e19, 2),
            "part_total_pct": round(part_tot, 2),
            "part_branches_productives_pct": round(part_prod, 2) if np.isfinite(part_prod) else np.nan,
            "croiss_ga_pct": round(ga, 2) if np.isfinite(ga) else np.nan,
            "cagr_2019_2026_pct": round(cagr, 2) if np.isfinite(cagr) else np.nan,
            "mourabaha_immo_mdh": np.nan,
            "part_immo_dans_participatif_pct": np.nan,
            "part_mourabaha_immo_pct": np.nan,
            "depots_total_participatifs_mdh": np.nan,
            "ratio_financements_depots_pct": np.nan,
            "notes": note,
        })

    # Bloc 2 : Finance participative (fin d'année 2018–2025 + 2026-10)
    t3 = pd.read_csv(DIR_1D / "03_finance_participative.csv").sort_values("date").copy()
    t3["dt"] = pd.to_datetime(t3["date"])
    t3["depots_total_mdh"] = t3["depots_a_vue_participatifs_mdh"] + t3["depots_investissement_mdh"]
    t3["ga_fin_pct"] = t3["financements_participatifs_total_mdh"].pct_change(12) * 100.0
    sub3 = t3[t3["date"].str.endswith("-12-31") | (t3["date"] == "2026-10-31")].copy()

    for _, r in sub3.iterrows():
        fin = float(r["financements_participatifs_total_mdh"])
        m_immo = float(r["mourabaha_immobiliere_mdh"])
        dep = float(r["depots_total_mdh"])
        recs.append({
            "bloc": "finance_participative",
            "date": r["date"],
            "label": "Banques & fenêtres participatives",
            "encours_mdh": round(fin, 2),
            "encours_ref_2019_mdh": np.nan,
            "part_total_pct": np.nan,
            "part_branches_productives_pct": np.nan,
            "croiss_ga_pct": round(float(r["ga_fin_pct"]), 2) if pd.notna(r["ga_fin_pct"]) else np.nan,
            "cagr_2019_2026_pct": np.nan,
            "mourabaha_immo_mdh": round(m_immo, 2),
            "part_immo_dans_participatif_pct": round(m_immo / fin * 100.0, 2) if fin > 0 else np.nan,
            "part_mourabaha_immo_pct": round(float(r["part_mourabaha_immo_pct"]), 2),
            "depots_total_participatifs_mdh": round(dep, 2),
            "ratio_financements_depots_pct": round(fin / dep * 100.0, 1) if dep > 0 else np.nan,
            "notes": "BAM T04 ; part_mourabaha_immo_pct = mourabaha immo / credit_immobilier_mdh (T12 r08 inclut déjà participatif habitat).",
        })

    out = pd.DataFrame(recs)
    out.to_csv(OUT_TAB / "tab_20_secteurs_participatif_1d.csv", index=False)
    return out


def build_tab21() -> pd.DataFrame:
    """tab_21_detenteurs_bdt_1d.csv : 2 périmètres strictement séparés (BAM marché vs DTFE nominal)."""
    t4 = pd.read_csv(DIR_1D / "04_detenteurs_dette_interieure_bdt.csv")
    recs: list[dict[str, Any]] = []

    for perim, ass_key in [
        ("BAM_comptes_patrimoine", "Assurances_et_Retraites_CDG"),
        ("DTFE_BDT_adjudication", "Assurances_et_Retraites"),
    ]:
        sub = t4[t4["perimetre"] == perim].copy()
        piv_p = sub.pivot(index="annee", columns="detenteur", values="part_pct").sort_index()
        piv_m = sub.pivot(index="annee", columns="detenteur", values="encours_mmdh").sort_index()
        y0 = int(piv_p.index.min())
        for yr in piv_p.index:
            pb = float(piv_p.loc[yr, "Banques"])
            po = float(piv_p.loc[yr, "OPCVM"])
            par = float(piv_p.loc[yr, ass_key])
            pau = float(piv_p.loc[yr, "Autres_et_Non_residents"])
            tot_m = float(piv_m.loc[yr, "Total"])
            recs.append({
                "perimetre": perim,
                "annee": int(yr),
                "encours_total_mmdh": round(tot_m, 3),
                "banques_mmdh": round(float(piv_m.loc[yr, "Banques"]), 3),
                "opcvm_mmdh": round(float(piv_m.loc[yr, "OPCVM"]), 3),
                "ass_ret_mmdh": round(float(piv_m.loc[yr, ass_key]), 3),
                "autres_mmdh": round(float(piv_m.loc[yr, "Autres_et_Non_residents"]), 3),
                "part_banques_pct": round(pb, 2),
                "part_opcvm_pct": round(po, 2),
                "part_ass_ret_pct": round(par, 2),
                "part_autres_pct": round(pau, 2),
                "ecart_opcvm_minus_banques_pt": round(po - pb, 2),
                "part_banques_plus_opcvm_pct": round(pb + po, 2),
                "delta_part_banques_depuis_debut_pt": round(pb - float(piv_p.loc[y0, "Banques"]), 2),
                "delta_part_opcvm_depuis_debut_pt": round(po - float(piv_p.loc[y0, "OPCVM"]), 2),
                "note_perimetre": (
                    "BAM T03/T05/T25/T29/T30/T33 (titres AC, valeur marché OPCVM) rapportés à la dette intérieure totale Trésor ; inclut CDG."
                    if perim == "BAM_comptes_patrimoine"
                    else "MEF/DTFE Rapports Dette publique (BDT par adjudication, valeur nominale) ; BAM/non-résidents dans Autres."
                ),
            })

    out = pd.DataFrame(recs)
    out.to_csv(OUT_TAB / "tab_21_detenteurs_bdt_1d.csv", index=False)
    return out


def build_tab22() -> pd.DataFrame:
    """tab_22_exterieur_climat_1d.csv : moteurs AOR (2010–2025) & comparaison sécheresse vs normal."""
    t5 = pd.read_csv(DIR_1D / "05_aor_balance_ext_change.csv")
    t5a = t5[t5["frequence"] == "annuel"].copy().sort_values("date")

    recs: list[dict[str, Any]] = []
    for _, r in t5a.iterrows():
        mre = float(r["transferts_mre_mmdh"]) if pd.notna(r["transferts_mre_mmdh"]) else np.nan
        voy = float(r["recettes_voyages_mmdh"]) if pd.notna(r["recettes_voyages_mmdh"]) else np.nan
        dc = float(r["deficit_commercial_mmdh"]) if pd.notna(r["deficit_commercial_mmdh"]) else np.nan
        sum_mv = (mre + voy) if (np.isfinite(mre) and np.isfinite(voy)) else np.nan
        couv_dc = (sum_mv / abs(dc) * 100.0) if (np.isfinite(sum_mv) and np.isfinite(dc) and dc < 0) else np.nan
        recs.append({
            "bloc": "moteurs_aor_annuel",
            "categorie": r["date"],
            "n_annees": 1,
            "aor_mmdh": round(float(r["aor_mmdh"]), 3) if pd.notna(r["aor_mmdh"]) else np.nan,
            "couverture_importations_mois": float(r["couverture_importations_mois"]) if pd.notna(r["couverture_importations_mois"]) else np.nan,
            "transferts_mre_mmdh": round(mre, 3) if np.isfinite(mre) else np.nan,
            "recettes_voyages_mmdh": round(voy, 3) if np.isfinite(voy) else np.nan,
            "ecart_voyages_minus_mre_mmdh": round(voy - mre, 3) if (np.isfinite(mre) and np.isfinite(voy)) else np.nan,
            "mre_plus_voyages_mmdh": round(sum_mv, 3) if np.isfinite(sum_mv) else np.nan,
            "taux_couv_deficit_comm_pct": round(couv_dc, 1) if np.isfinite(couv_dc) else np.nan,
            "ide_flux_net_mmdh": round(float(r["ide_flux_net_mmdh"]), 3) if pd.notna(r["ide_flux_net_mmdh"]) else np.nan,
            "compte_courant_pct_pib": round(float(r["compte_courant_pct_pib"]), 2) if pd.notna(r["compte_courant_pct_pib"]) else np.nan,
            "taux_change_mad_eur_moy": round(float(r["taux_change_mad_eur_moy"]), 4) if pd.notna(r["taux_change_mad_eur_moy"]) else np.nan,
            "taux_change_mad_usd_moy": round(float(r["taux_change_mad_usd_moy"]), 4) if pd.notna(r["taux_change_mad_usd_moy"]) else np.nan,
            "regime_bande_fluctuation_pct": float(r["regime_bande_fluctuation_pct"]),
            "production_cerealiere_mqx": np.nan,
            "croiss_pib_agricole_pct": np.nan,
            "croiss_pib_non_agricole_pct": np.nan,
            "ipc_global_pct": np.nan,
            "ipc_alimentaire_pct": np.nan,
            "ipc_sous_jacent_pct": np.nan,
            "ecart_alim_minus_core_pt": np.nan,
            "importations_ble_mmdh": np.nan,
            "facture_energetique_mmdh": np.nan,
            "notes": "",
        })

    # Bloc 2 : Sécheresse (flag=1) vs Normal (flag=0) sur 2007–2025 (complet) et 2015–2025 (Base 2014)
    t6 = pd.read_csv(DIR_1D / "06_canal_climatique_secheresse.csv")
    t6a = t6[t6["frequence"] == "annuel"].copy()
    t6a["yr"] = t6a["date"].astype(int)
    t6a["ecart_alim_minus_core_pt"] = t6a["ipc_alimentaire_pct"] - t6a["ipc_sous_jacent_pct"]

    for win_lbl, sub in [
        ("2007_2025", t6a),
        ("2015_2025_B2014", t6a[t6a["yr"] >= 2015]),
    ]:
        for flag_val, flag_lbl in [(1.0, "Secheresse"), (0.0, "Normal")]:
            g = sub[sub["flag_annee_secheresse"] == flag_val]
            recs.append({
                "bloc": "secheresse_vs_normal",
                "categorie": f"{win_lbl}_{flag_lbl}",
                "n_annees": int(len(g)),
                "aor_mmdh": np.nan, "couverture_importations_mois": np.nan,
                "transferts_mre_mmdh": np.nan, "recettes_voyages_mmdh": np.nan,
                "ecart_voyages_minus_mre_mmdh": np.nan, "mre_plus_voyages_mmdh": np.nan,
                "taux_couv_deficit_comm_pct": np.nan, "ide_flux_net_mmdh": np.nan,
                "compte_courant_pct_pib": np.nan, "taux_change_mad_eur_moy": np.nan,
                "taux_change_mad_usd_moy": np.nan, "regime_bande_fluctuation_pct": np.nan,
                "production_cerealiere_mqx": round(float(g["production_cerealiere_mqx"].mean()), 2),
                "croiss_pib_agricole_pct": round(float(g["croiss_pib_agricole_pct"].mean()), 2) if g["croiss_pib_agricole_pct"].notna().any() else np.nan,
                "croiss_pib_non_agricole_pct": round(float(g["croiss_pib_non_agricole_pct"].mean()), 2) if g["croiss_pib_non_agricole_pct"].notna().any() else np.nan,
                "ipc_global_pct": round(float(g["ipc_global_pct"].mean()), 2) if g["ipc_global_pct"].notna().any() else np.nan,
                "ipc_alimentaire_pct": round(float(g["ipc_alimentaire_pct"].mean()), 2) if g["ipc_alimentaire_pct"].notna().any() else np.nan,
                "ipc_sous_jacent_pct": round(float(g["ipc_sous_jacent_pct"].mean()), 2) if g["ipc_sous_jacent_pct"].notna().any() else np.nan,
                "ecart_alim_minus_core_pt": round(float(g["ecart_alim_minus_core_pt"].mean()), 2) if g["ecart_alim_minus_core_pt"].notna().any() else np.nan,
                "importations_ble_mmdh": round(float(g["importations_cereales_mmdh"].mean()), 2) if g["importations_cereales_mmdh"].notna().any() else np.nan,
                "facture_energetique_mmdh": round(float(g["facture_energetique_mmdh"].mean()), 2) if g["facture_energetique_mmdh"].notna().any() else np.nan,
                "notes": f"Moyenne sur années {list(g['date'])} ; règle objective : récolte < 50 MQx ou VA agri < -5 %.",
            })

    out = pd.DataFrame(recs)
    out.to_csv(OUT_TAB / "tab_22_exterieur_climat_1d.csv", index=False)
    return out


def build_tab23() -> pd.DataFrame:
    """tab_23_benchmark_chantiers_1d.csv : benchmark international (hors cash/M3) + chantiers 2026–2030."""
    t7 = pd.read_csv(DIR_1D / "07_benchmark_international.csv")
    sub7 = t7[t7["is_latest"] & (t7["indicateur"] != "cash_pct_m3")].copy()

    recs: list[dict[str, Any]] = []
    for ind, g in sub7.groupby("indicateur"):
        g = g.sort_values("valeur", ascending=False).reset_index(drop=True)
        mar_row = g[g["pays_code"] == "MAR"]
        mar_val = float(mar_row["valeur"].iloc[0]) if len(mar_row) else np.nan
        mar_rank = int(mar_row.index[0] + 1) if len(mar_row) else np.nan
        n_grp = len(g)
        for idx, r in g.iterrows():
            recs.append({
                "bloc": "benchmark_latest",
                "categorie_perimetre": ind,
                "label": r["pays_nom"],
                "pays_code": r["pays_code"],
                "valeur_ou_enveloppe": round(float(r["valeur"]), 3),
                "unite": "pct",
                "annee_ref_ou_horizon": str(int(r["annee_ref"])),
                "ecart_vs_maroc_pt": round(float(r["valeur"]) - mar_val, 2) if np.isfinite(mar_val) else np.nan,
                "rang_desc": int(idx + 1),
                "n_comparables": n_grp,
                "rang_maroc": mar_rank,
                "secteur_ou_source": r["source_id"],
                "notes": r["notes"],
            })

    # Bloc 2 : Chantiers 2026–2030 (EEP macro strictement séparée des programmes individuels)
    t8 = pd.read_csv(DIR_1D / "08_calendrier_chantiers_2026_2030.csv")
    for _, r in t8.iterrows():
        prog = str(r["programme"])
        env = r["enveloppe_totale_mmdh"]
        if "Investissements annuels cumulés des EEP" in prog:
            cat = "reference_macro_EEP_non_additive"
            note = "Référence macro agrégée (PLF 2026 DEPP : 179,7+159,0+167,5) — NE PAS additionner aux programmes sectoriels individuels."
        elif pd.isna(env):
            cat = "programme_enveloppe_NA"
            note = str(r["statut_2026"])
        else:
            cat = "programme_sectoriel_chiffre"
            note = str(r["statut_2026"])

        recs.append({
            "bloc": "chantiers_2026_2030",
            "categorie_perimetre": cat,
            "label": prog,
            "pays_code": "MAR",
            "valeur_ou_enveloppe": round(float(env), 2) if pd.notna(env) else np.nan,
            "unite": "MMDH",
            "annee_ref_ou_horizon": f"{int(r['horizon_debut'])}-{int(r['horizon_fin'])}",
            "ecart_vs_maroc_pt": np.nan,
            "rang_desc": np.nan,
            "n_comparables": np.nan,
            "rang_maroc": np.nan,
            "secteur_ou_source": f"{r['secteur']} | {r['source_officielle']}",
            "notes": note,
        })

    out = pd.DataFrame(recs)
    out.to_csv(OUT_TAB / "tab_23_benchmark_chantiers_1d.csv", index=False)
    return out


def main() -> None:
    print("=== Sprint 1D-2 — Exécution de 15_analysis_1d.py ===")
    t19 = build_tab19(); print(f"[OK] tab_19_ces_risque_net_1d.csv ({len(t19)} rows)")
    t20 = build_tab20(); print(f"[OK] tab_20_secteurs_participatif_1d.csv ({len(t20)} rows)")
    t21 = build_tab21(); print(f"[OK] tab_21_detenteurs_bdt_1d.csv ({len(t21)} rows)")
    t22 = build_tab22(); print(f"[OK] tab_22_exterieur_climat_1d.csv ({len(t22)} rows)")
    t23 = build_tab23(); print(f"[OK] tab_23_benchmark_chantiers_1d.csv ({len(t23)} rows)")

    print("\n--- Chiffres clés vérifiés ---")
    r25 = t19[t19["annee"] == 2025].iloc[0]
    print(f"M1 2025: CES={r25['taux_ces_global_pct']}% | ENF={r25['taux_ces_entreprises_pct']}% | Mén={r25['taux_ces_menages_pct']}% | Cov={r25['taux_couverture_provisions_global_pct']}% | Risque net={r25['risque_net_non_provisionne_mmdh']:.1f} MMDH ({r25['risque_net_pct_credit_total']:.2f}% créd. total)")
    print("M2 2026-Q3 (top branches + Services/Autres):")
    print(t20[t20["bloc"] == "branches_2026Q3"][["label", "encours_mdh", "part_total_pct", "part_branches_productives_pct", "croiss_ga_pct", "cagr_2019_2026_pct"]].sort_values("encours_mdh", ascending=False).to_string(index=False))
    fp_last = t20[t20["bloc"] == "finance_participative"].iloc[-1]
    print(f"M3 2026-10: Total={fp_last['encours_mdh']:.1f} MDH | Mourabaha immo={fp_last['mourabaha_immo_mdh']:.1f} MDH ({fp_last['part_mourabaha_immo_pct']:.2f}% immo total) | Dépôts={fp_last['depots_total_participatifs_mdh']:.1f} MDH | Fin/Dép={fp_last['ratio_financements_depots_pct']:.1f}%")
    print("M4 2025 (2 périmètres séparés):")
    print(t21[t21["annee"] == 2025][["perimetre", "encours_total_mmdh", "part_banques_pct", "part_opcvm_pct", "part_ass_ret_pct", "part_autres_pct", "ecart_opcvm_minus_banques_pt"]].to_string(index=False))
    ext25 = t22[(t22["bloc"] == "moteurs_aor_annuel") & (t22["categorie"] == "2025")].iloc[0]
    print(f"M5 2025: AOR={ext25['aor_mmdh']:.1f} MMDH ({ext25['couverture_importations_mois']} mois) | Voyages={ext25['recettes_voyages_mmdh']:.1f} vs MRE={ext25['transferts_mre_mmdh']:.1f} (écart={ext25['ecart_voyages_minus_mre_mmdh']:+.1f} MMDH) | Couv déficit comm={ext25['taux_couv_deficit_comm_pct']:.1f}%")
    print("M6 Sécheresse vs Normal:")
    print(t22[t22["bloc"] == "secheresse_vs_normal"][["categorie", "n_annees", "production_cerealiere_mqx", "croiss_pib_agricole_pct", "croiss_pib_non_agricole_pct", "ipc_global_pct", "ipc_alimentaire_pct", "ipc_sous_jacent_pct", "ecart_alim_minus_core_pt", "importations_ble_mmdh"]].to_string(index=False))
    print("M7 Rang Maroc (hors cash/M3):")
    print(t23[(t23["bloc"] == "benchmark_latest") & (t23["pays_code"] == "MAR")][["categorie_perimetre", "valeur_ou_enveloppe", "annee_ref_ou_horizon", "rang_maroc", "n_comparables"]].to_string(index=False))


if __name__ == "__main__":
    main()
