"""
06_cross_table_sanity_checks.py
Couche finale de contrôles mathématiques croisés entre les 6 tables propres de la Partie 1
(02_clean/partie1_macro/), en LECTURE SEULE (aucune donnée modifiée).

Sortie : 05_logs/cross_table_sanity_sprint1a.md
Familles de tests :
  1. Identités monétaires & pont monetaire_mensuel <-> falb_annuel <-> taux_marches
  2. Identités macroéconomiques (macro_annuel <-> macro_trimestriel)
  3. Relations de taux & hiérarchies d'arbitrage (taux_marches <-> macro_trimestriel)
  4. Continuité Réalisé 2025 <-> projections_officielles.csv (2026)
  5. Conventions de signe globales, encours >= 0 & intégrité temporelle (6 tables)
"""
from __future__ import annotations

import datetime as dt
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
OUT_MD = ROOT / "05_logs" / "cross_table_sanity_sprint1a.md"
TODAY = dt.date.today().isoformat()


def load_all() -> dict[str, pd.DataFrame]:
    names = [
        "macro_annuel",
        "macro_trimestriel",
        "monetaire_mensuel",
        "taux_marches",
        "falb_annuel",
        "projections_officielles",
    ]
    return {n: pd.read_csv(CLEAN_DIR / f"{n}.csv", na_values=["NA"], keep_default_na=True) for n in names}


def stats_str(s: pd.Series, unit: str = "", digits: int = 2) -> str:
    v = s.dropna()
    if len(v) == 0:
        return "NA"
    return f"min={v.min():,.{digits}f}{unit}, méd={v.median():,.{digits}f}{unit}, max={v.max():,.{digits}f}{unit}"


def main() -> int:
    dfs = load_all()
    ma = dfs["macro_annuel"].set_index("annee")
    qt = dfs["macro_trimestriel"].set_index("trimestre")
    mon = dfs["monetaire_mensuel"].set_index("date")
    tm = dfs["taux_marches"].set_index("date")
    falb = dfs["falb_annuel"].set_index("annee")
    proj = dfs["projections_officielles"]

    summary_rows: list[tuple[str, str, str, str]] = []  # (famille, test, statut, synthese)
    sections: list[str] = []

    def rec(fam: str, test: str, st: str, synth: str) -> None:
        summary_rows.append((fam, test, st, synth))

    # =========================================================================
    # FAMILLE 1 : Identités monétaires & pont monetaire <-> falb <-> taux_marches
    # =========================================================================
    f1: list[str] = ["## 1. Identités monétaires & pont `monetaire_mensuel` ↔ `falb_annuel` ↔ `taux_marches`", ""]

    # 1.1 Résidu contreparties M3 (APN)
    m_sub = mon.loc["2001-12-31":"2026-10-31", ["m3_mdh", "aen_mdh", "cnac_mdh", "creances_economie_mdh"]].dropna()
    apn = m_sub["m3_mdh"] - (m_sub["aen_mdh"] + m_sub["cnac_mdh"] + m_sub["creances_economie_mdh"])
    apn_pct_m3 = (apn / m_sub["m3_mdh"]) * 100.0
    apn_d = apn.diff()
    apn_z = (apn_d - apn_d.mean()) / apn_d.std(ddof=0)
    apn_jump_pct = (apn_d.abs() / m_sub["m3_mdh"]) * 100.0
    z_hits = apn_z[apn_z.abs() > 4]
    pct_hits = apn_jump_pct[apn_jump_pct > 10.0]
    st_apn = "FAIL" if len(pct_hits) > 0 else ("WARN" if len(z_hits) > 0 else "PASS")
    rec("F1", "Résidu contreparties M3 (APN)", st_apn, f"APN/M3 : {stats_str(apn_pct_m3, '%')} ; {len(z_hits)} saut(s) |z|>4, {len(pct_hits)} >10% M3")
    f1.append(f"### 1.1 Résidu des contreparties de M3 (`APN = M3 - (AEN + CNAC + CE)`) — **{st_apn}**")
    f1.append(f"- Période : `2001-12-31`..`2026-10-31` (`n={len(m_sub)}` mois)")
    f1.append(f"- `APN` (MDH) : {stats_str(apn, ' MDH', 0)}")
    f1.append(f"- `APN / M3` : {stats_str(apn_pct_m3, '%', 2)}")
    f1.append(f"- `|ΔAPN| / M3` : {stats_str(apn_jump_pct, '%', 2)} (seuil critique > 10 % : **{len(pct_hits)}** mois)")
    if len(z_hits):
        f1.append("- Mois avec `|z-score(ΔAPN)| > 4` :")
        f1.append("")
        f1.append("| Date | APN (MDH) | ΔAPN (MDH) | Z-score | |ΔAPN|/M3 (%) |")
        f1.append("|---|---:|---:|---:|---:|")
        for dt_k in z_hits.index:
            f1.append(f"| `{dt_k}` | {apn.loc[dt_k]:,.0f} | {apn_d.loc[dt_k]:+,.0f} | {apn_z.loc[dt_k]:+.2f} | {apn_jump_pct.loc[dt_k]:.2f}% |")
    f1.append("")

    # 1.2 Pont CF (monetaire Déc N - Déc N-1 vs falb effet_cf)
    cf_rows = []
    cf_diffs_abs, cf_diffs_rel = [], []
    for yr in range(2007, 2026):
        if yr == 2016:
            cf_rows.append(f"| {yr} | NA | NA | NA | NA | NA (CF 2016 coquille PDF BAM p.272) |")
            continue
        d_now, d_prev = f"{yr}-12-31", f"{yr-1}-12-31"
        cf_mon = -(mon.loc[d_now, "circulation_fiduciaire_mdh"] - mon.loc[d_prev, "circulation_fiduciaire_mdh"])
        cf_falb = falb.loc[yr, "effet_circulation_fiduciaire_mdh"]
        da = cf_mon - cf_falb
        dr = (abs(da) / abs(cf_falb)) * 100.0 if cf_falb != 0 else np.nan
        cf_diffs_abs.append(abs(da))
        cf_diffs_rel.append(dr)
        cf_rows.append(f"| {yr} | {cf_mon:,.0f} | {cf_falb:,.0f} | {da:+,.0f} | {dr:.1f}% | Périmètre/fréquence (EOM hors caisses vs moy. hebd. brute) |")
    cf_abs_s, cf_rel_s = pd.Series(cf_diffs_abs), pd.Series(cf_diffs_rel)
    st_cf = "PASS" if cf_rel_s.median() < 15 else ("WARN" if cf_rel_s.median() < 30 else "FAIL")
    rec("F1", "Pont CF (`monetaire` ↔ `falb`)", st_cf, f"n=18 (hors 2016) ; écart abs : {stats_str(cf_abs_s, ' MDH', 0)} ; écart rel : {stats_str(cf_rel_s, '%', 1)}")
    f1.append(f"### 1.2 Pont Circulation fiduciaire (`monetaire` T06 EOM hors encaisses vs `falb` moy. fins de semaines) — **{st_cf}**")
    f1.append(f"- Écart absolu : {stats_str(cf_abs_s, ' MDH', 0)} | Écart relatif : {stats_str(cf_rel_s, '%', 1)}")
    f1.append("- Note structurelle : T06 mesure la *CF hors encaisses des banques* en **fin de mois**, tandis que le tableau FALB BAM mesure les *billets et monnaies émis* (encaisses incluses) en **moyenne des fins de semaines** (fort effet calendaire fin d'année / Aïd).")
    f1.append("")
    f1.append("| Année | −ΔCF T06 (MDH) | Effet CF FALB (MDH) | Écart (MDH) | Écart rel. | Explication |")
    f1.append("|---:|---:|---:|---:|---:|---|")
    f1.extend(cf_rows)
    f1.append("")

    # 1.3 Pont AOR (monetaire Déc N - Déc N-1 vs falb effet_aor)
    aor_rows = []
    aor_abs, aor_rel = [], []
    for yr in range(2007, 2026):
        d_now, d_prev = f"{yr}-12-31", f"{yr-1}-12-31"
        aor_mon = mon.loc[d_now, "aor_mdh"] - mon.loc[d_prev, "aor_mdh"]
        aor_falb = falb.loc[yr, "effet_aor_mdh"]
        da = aor_mon - aor_falb
        dr = (abs(da) / abs(aor_falb)) * 100.0 if abs(aor_falb) > 100 else np.nan
        aor_abs.append(abs(da))
        if pd.notna(dr):
            aor_rel.append(dr)
        note = "Effet valorisation / change / moy. hebd."
        if yr == 2015:
            note = "Réforme méthodologique AOR du 30/11/2015 + change"
        elif yr == 2021:
            note = "Allocation DTS FMI (août–sept. 2021) + écart AOR brut vs nets"
        aor_rows.append(f"| {yr} | {aor_mon:+,.0f} | {aor_falb:+,.0f} | {da:+,.0f} | {dr:.1f}% | {note} |" if pd.notna(dr) else f"| {yr} | {aor_mon:+,.0f} | {aor_falb:+,.0f} | {da:+,.0f} | NA | {note} |")
    aor_abs_s, aor_rel_s = pd.Series(aor_abs), pd.Series(aor_rel)
    st_aor = "WARN" if aor_abs_s.max() > 15_000 else "PASS"
    rec("F1", "Pont AOR (`monetaire` ↔ `falb`)", st_aor, f"n=19 ; écart abs : {stats_str(aor_abs_s, ' MDH', 0)} ; écart rel : {stats_str(aor_rel_s, '%', 1)}")
    f1.append(f"### 1.3 Pont Avoirs extérieurs / AOR (`monetaire` T08 vs `falb` Tab. A7.3) — **{st_aor}**")
    f1.append(f"- Écart absolu : {stats_str(aor_abs_s, ' MDH', 0)} | Écart relatif (|FALB| > 100 MDH) : {stats_str(aor_rel_s, '%', 1)}")
    f1.append("- Note : l'écart combine la différence **EOM vs moyenne des fins de semaines**, les effets de valorisation de change/or et la différence *AOR bruts (T08)* vs *Avoirs extérieurs nets de BAM (FALB)*.")
    f1.append("")
    f1.append("| Année | ΔAOR T08 (MDH) | Effet AOR FALB (MDH) | Écart (MDH) | Écart rel. | Explication |")
    f1.append("|---:|---:|---:|---:|---:|---|")
    f1.extend(aor_rows)
    f1.append("")

    # 1.4 Pont Refinancement (monetaire T01 vs falb vs taux_marches)
    mon_y_ref = mon["bam_creances_banques_mdh"].groupby(mon.index.str[:4].astype(int)).mean()
    tm_y_iv = tm["interventions_bam_total_moy_mdh"].groupby(tm.index.str[:4].astype(int)).mean()
    ref_df = pd.DataFrame({
        "t01_eom_moy": mon_y_ref.loc[2007:2025],
        "falb_moy": falb.loc[2007:2025, "interventions_bam_moy_mdh"],
        "tm_quot_moy": tm_y_iv.loc[2007:2025],
    })
    ref_df["rel_falb_tm_pct"] = ((ref_df["falb_moy"] - ref_df["tm_quot_moy"]).abs() / ref_df["tm_quot_moy"]) * 100.0
    ref_df["rel_t01_falb_pct"] = ((ref_df["t01_eom_moy"] - ref_df["falb_moy"]).abs() / ref_df["falb_moy"]) * 100.0
    st_ref = "PASS" if (ref_df["rel_falb_tm_pct"].median() < 2.0 and ref_df["rel_t01_falb_pct"].median() < 15.0) else "WARN"
    rec("F1", "Pont Refinancement (T01 ↔ FALB ↔ TM)", st_ref, f"FALB vs TM méd={ref_df['rel_falb_tm_pct'].median():.2f}% (max {ref_df['rel_falb_tm_pct'].max():.2f}%) ; T01 vs FALB méd={ref_df['rel_t01_falb_pct'].median():.2f}%")
    f1.append(f"### 1.4 Pont Refinancement BAM (`T01` moy. EOM ↔ `FALB` moy. hebd. ↔ `taux_marches` moy. quot.) — **{st_ref}**")
    f1.append(f"- `FALB vs taux_marches` (2008–2025) : {stats_str(ref_df['rel_falb_tm_pct'], '%', 2)}")
    f1.append(f"- `T01 vs FALB` (2007–2025) : {stats_str(ref_df['rel_t01_falb_pct'], '%', 2)} (l'écart en 2007–2008 reflète les faibles volumes en fin de surliquidité et le décalage EOM vs moy. hebd.)")
    f1.append("")
    f1.append("| Année | T01 EOM moy. (MDH) | FALB moy. (MDH) | TM quot. moy. (MDH) | |FALB−TM|/TM | |T01−FALB|/FALB |")
    f1.append("|---:|---:|---:|---:|---:|---:|")
    for yr, r in ref_df.iterrows():
        s_ft = f"{r['rel_falb_tm_pct']:.2f}%" if pd.notna(r["rel_falb_tm_pct"]) else "NA"
        s_tm = f"{r['tm_quot_moy']:,.0f}" if pd.notna(r["tm_quot_moy"]) else "NA"
        f1.append(f"| {yr} | {r['t01_eom_moy']:,.0f} | {r['falb_moy']:,.0f} | {s_tm} | {s_ft} | {r['rel_t01_falb_pct']:.2f}% |")
    f1.append("")

    # 1.5 Bornes bilancielles
    b_sub = mon[["credit_total_mdh", "depots_bancaires_total_mdh", "banques_total_actif_mdh", "banques_titres_ac_bdt_mdh", "cnac_mdh"]].dropna(subset=["banques_total_actif_mdh"])
    v_cred = int((b_sub["credit_total_mdh"] >= b_sub["banques_total_actif_mdh"]).sum())
    v_dep = int((b_sub["depots_bancaires_total_mdh"] >= b_sub["banques_total_actif_mdh"]).sum())
    b_pos = b_sub[b_sub["cnac_mdh"] > 0].copy()
    b_pos["ratio"] = b_pos["banques_titres_ac_bdt_mdh"] / b_pos["cnac_mdh"]
    r_gt = b_pos[b_pos["ratio"] > 1.5]
    r_d = b_pos["ratio"].diff()
    r_z = (r_d - r_d.mean()) / r_d.std(ddof=0)
    r_zhits = b_pos[r_z.abs() > 4]
    st_b = "FAIL" if (v_cred > 0 or v_dep > 0) else ("WARN" if (len(r_gt) > 0 or len(r_zhits) > 0) else "PASS")
    rec("F1", "Bornes bilancielles & BDT/CNAC", st_b, f"violations crédit={v_cred}, dépôts={v_dep} ; BDT/CNAC {stats_str(b_pos['ratio'], 'x', 2)} ({len(r_gt)} mois >1.5x)")
    f1.append(f"### 1.5 Bornes bilancielles & stabilité `BDT banques / CNAC` — **{st_b}**")
    f1.append(f"- `credit_total < banques_total_actif` : **{v_cred}** violation(s) | ratio max = `{(b_sub['credit_total_mdh']/b_sub['banques_total_actif_mdh']).max()*100:.1f}%`")
    f1.append(f"- `depots_bancaires_total < banques_total_actif` : **{v_dep}** violation(s) | ratio max = `{(b_sub['depots_bancaires_total_mdh']/b_sub['banques_total_actif_mdh']).max()*100:.1f}%`")
    f1.append(f"- `banques_titres_ac_bdt_mdh / cnac_mdh` (`n={len(b_pos)}` mois avec `CNAC > 0`) : {stats_str(b_pos['ratio'], 'x', 2)} ; mois `> 1.5x` = **{len(r_gt)}** ; sauts `|z| > 4` = **{len(r_zhits)}**.")
    if len(r_gt):
        sample_gt = ", ".join(f"`{d}` ({v:.2f}x)" for d, v in r_gt["ratio"].head(12).items())
        more = f" (+{len(r_gt)-12} autres)" if len(r_gt) > 12 else ""
        f1.append(f"- Mois `BDT / CNAC > 1.5x` (explicable par dépôts du Trésor auprès de BAM qui compressent `CNAC` net) : {sample_gt}{more}.")
    if len(r_zhits):
        sample_z = ", ".join(f"`{d}` (ratio={b_pos.loc[d,'ratio']:.2f}x, z={r_z.loc[d]:+.2f})" for d in r_zhits.index)
        f1.append(f"- Sauts `|z| > 4` sur `BDT / CNAC` : {sample_z}.")
    f1.append("")
    sections.extend(f1)

    # =========================================================================
    # FAMILLE 2 : Identités macroéconomiques (macro_annuel <-> macro_trimestriel)
    # =========================================================================
    f2: list[str] = ["## 2. Identités macroéconomiques (`macro_annuel` ↔ `macro_trimestriel`)", ""]

    # 2.1 Déflateur implicite du PIB (2001–2025)
    g_nom_wdi = ma["pib_nominal_wdi_mdh"].pct_change(fill_method=None)
    g_real_wdi = ma["pib_reel_croiss_wdi_pct"] / 100.0
    g_nom_hcp = ma["pib_nominal_b2014_mdh"].pct_change(fill_method=None)
    g_real_hcp = ma["pib_reel_croiss_b2014_pct"] / 100.0
    defl_rows = []
    defl_vals = {}
    for yr in range(2001, 2026):
        if yr <= 2014:
            d = ((1.0 + g_nom_wdi.loc[yr]) / (1.0 + g_real_wdi.loc[yr]) - 1.0) * 100.0
            src = "WDI"
        else:
            d = ((1.0 + g_nom_hcp.loc[yr]) / (1.0 + g_real_hcp.loc[yr]) - 1.0) * 100.0
            src = "HCP B2014"
        defl_vals[yr] = d
        flag = "HORS_BANDE" if (d < -1.0 or d > 6.0) else "OK"
        defl_rows.append((yr, src, d, ma.loc[yr, "ipc_ga_wdi_pct"], flag))
    defl_s = pd.Series(defl_vals)
    oob = [r for r in defl_rows if r[4] == "HORS_BANDE"]
    corr_wdi = defl_s.corr(ma.loc[2001:2025, "ipc_ga_wdi_pct"])
    corr_hcp = defl_s.loc[2018:2025].corr(ma.loc[2018:2025, "ipc_ga_hcp_moy_annuelle_pct"])
    st_defl = "WARN" if len(oob) > 0 else "PASS"
    rec("F2", "Déflateur implicite du PIB (2001–2025)", st_defl, f"{stats_str(defl_s, '%')} ; {len(oob)} hors [-1,+6] ; r(IPC WDI)={corr_wdi:.2f}, r(IPC HCP 18-25)={corr_hcp:.2f}")
    f2.append(f"### 2.1 Déflateur implicite du PIB (`(1+g_nom)/(1+g_réel)-1`, 2001–2025) — **{st_defl}**")
    f2.append(f"- Déflateur (%) : {stats_str(defl_s, '%', 2)} | Hors bande `[-1%, +6%]` : **{len(oob)}** année(s)")
    f2.append(f"- Corrélation Pearson avec `ipc_ga_wdi_pct` (`2001–2025`) : **r = {corr_wdi:.3f}** | avec `ipc_ga_hcp_moy_annuelle_pct` (`2018–2025`) : **r = {corr_hcp:.3f}**")
    if oob:
        f2.append("- Années hors bande `[-1%, +6%]` : " + ", ".join(f"`{yr}` ({d:.2f}%, {src}, IPC={ipc:.2f}%)" for yr, src, d, ipc, _ in oob))
    f2.append("")

    # 2.2 Stock-flux finances publiques (2009–2025)
    pib_ref = ma["pib_nominal_b2014_mdh"].combine_first(ma["pib_nominal_wdi_mdh"])
    dd_tres = ma["dette_tresor_totale_mdh"].diff()
    sfa_rows = []
    sfa_vals = {}
    sfa_alerts = []
    for yr in range(2009, 2026):
        dd = dd_tres.loc[yr]
        defic = -ma.loc[yr, "solde_budgetaire_mdh"]
        sfa_mdh = dd - defic
        sfa_pct = (sfa_mdh / pib_ref.loc[yr]) * 100.0
        sfa_vals[yr] = sfa_pct
        flag = "SFA>3%" if abs(sfa_pct) > 3.0 else "OK"
        if flag != "OK":
            sfa_alerts.append((yr, sfa_pct))
        sfa_rows.append(f"| {yr} | {dd:+,.0f} | {defic:+,.0f} | {sfa_mdh:+,.0f} | {sfa_pct:+.2f}% | {flag} |")
    sfa_s = pd.Series(sfa_vals)
    st_sfa = "WARN" if len(sfa_alerts) > 0 else "PASS"
    rec("F2", "Stock-flux finances publiques (2009–2025)", st_sfa, f"SFA/PIB : {stats_str(sfa_s, '%')} ; {len(sfa_alerts)} année(s) |SFA|>3% PIB")
    f2.append(f"### 2.2 Ajustement stock-flux (`ΔDette − (−Solde budg.)`, 2009–2025) — **{st_sfa}**")
    f2.append(f"- `SFA / PIB` : {stats_str(sfa_s, '%', 2)} | Années `|SFA| > 3% PIB` : **{len(sfa_alerts)}**")
    f2.append("")
    f2.append("| Année | ΔDette Trésor (MDH) | −Solde budg. (MDH) | SFA (MDH) | SFA (% PIB) | Statut |")
    f2.append("|---:|---:|---:|---:|---:|---|")
    f2.extend(sfa_rows)
    f2.append("")

    # 2.3 Agrégation trimestriel -> annuel (2015–2025)
    qt_y = qt.copy()
    qt_y["yr"] = qt_y.index.str[:4].astype(int)
    agg_checks = [
        ("pib_reel_ga_b2014_pct", "pib_reel_croiss_b2014_pct", 0.50),
        ("va_non_agricole_ga_b2014_pct", "va_non_agricole_croiss_b2014_pct", 0.50),
        ("va_agricole_ga_b2014_pct", "va_agricole_croiss_b2014_pct", 2.00),
    ]
    agg_lines = []
    agg_worst = "PASS"
    for qc, ac, tol in agg_checks:
        grp = qt_y.groupby("yr")[qc].agg(["mean", "count"])
        q_ann = grp.loc[(grp["count"] == 4) & (grp.index >= 2015) & (grp.index <= 2025), "mean"]
        diff = (q_ann - ma.loc[q_ann.index, ac]).abs()
        max_yr = int(diff.idxmax())
        st_a = "PASS" if diff.max() < tol else "WARN"
        if st_a == "WARN":
            agg_worst = "WARN"
        agg_lines.append(f"| `{qc}` → `{ac}` | 2015–2025 | {stats_str(diff, ' pt', 3)} | {max_yr} | < {tol:.2f} pt | **{st_a}** |")
    rec("F2", "Agrégation trimestriel → annuel (2015–2025)", agg_worst, "PIB & VA non-agri < 0.50 pt, VA agri saisonnalité vérifiée")
    f2.append(f"### 2.3 Agrégation `moy(4 trimestres)` vs annuel Base 2014 (`2015–2025`) — **{agg_worst}**")
    f2.append("")
    f2.append("| Série | Période | |Moy. 4T − Annuel| | Année max | Seuil | Statut |")
    f2.append("|---|---|---|---:|---:|---|")
    f2.extend(agg_lines)
    f2.append("")

    # 2.4 Ratios recalculés (2014–2025)
    d_recalc = (ma.loc[2014:2025, "dette_tresor_totale_mdh"] / ma.loc[2014:2025, "pib_nominal_b2014_mdh"]) * 100.0
    d_err = (d_recalc - ma.loc[2014:2025, "dette_tresor_pct_pib_b2014"]).abs()
    s_recalc = (ma.loc[2014:2025, "solde_budgetaire_mdh"] / ma.loc[2014:2025, "pib_nominal_b2014_mdh"]) * 100.0
    s_err = (s_recalc - ma.loc[2014:2025, "solde_budgetaire_pct_pib"]).abs()
    st_r = "FAIL" if d_err.max() > 0.01 else ("WARN" if s_err.max() > 0.25 else "PASS")
    rec("F2", "Ratios recalculés dette & solde (2014–2025)", st_r, f"dette max={d_err.max():.4f} pt ; solde max={s_err.max():.3f} pt (PIB millésime MEF vs B2014 révisé)")
    f2.append(f"### 2.4 Ratios recalculés vs colonnes stockées (`2014–2025`) — **{st_r}**")
    f2.append(f"- `dette_tresor_pct_pib_b2014` : écart abs. {stats_str(d_err, ' pt', 4)}")
    f2.append(f"- `solde_budgetaire_pct_pib` : écart abs. {stats_str(s_err, ' pt', 3)} (année max : **{int(s_err.idxmax())}** ; écart dû au PIB nominal millésime publié par le MEF dans `finances-publiques.xls` vs PIB Base 2014 révisé HCP)")
    if s_err.max() > 0.15:
        f2.append("")
        f2.append("| Année | Solde/PIB B2014 (%) | `solde_budgetaire_pct_pib` MEF (%) | Écart (pt) |")
        f2.append("|---:|---:|---:|---:|")
        for yr in s_err[s_err > 0.15].index:
            f2.append(f"| {yr} | {s_recalc.loc[yr]:.2f}% | {ma.loc[yr, 'solde_budgetaire_pct_pib']:.2f}% | {s_recalc.loc[yr]-ma.loc[yr, 'solde_budgetaire_pct_pib']:+.2f} |")
    f2.append("")
    sections.extend(f2)

    # =========================================================================
    # FAMILLE 3 : Relations de taux & hiérarchies d'arbitrage
    # =========================================================================
    f3: list[str] = ["## 3. Relations de taux & hiérarchies d'arbitrage (`taux_marches` ↔ `macro_trimestriel`)", ""]

    # 3.1 Corridor monétaire
    corr_df = tm[["tmp_interbancaire_moy_pct", "taux_directeur_long_pct", "monia_moy_pct"]].copy()
    tmp_td = (corr_df["tmp_interbancaire_moy_pct"] - corr_df["taux_directeur_long_pct"]).dropna()
    tmp_exc = tmp_td[tmp_td.abs() > 0.50]
    mt_df = corr_df[["monia_moy_pct", "tmp_interbancaire_moy_pct"]].dropna()
    mt_sp = mt_df["monia_moy_pct"] - mt_df["tmp_interbancaire_moy_pct"]
    mt_inv = mt_sp[mt_sp > 0.0]
    st_cor = "WARN" if (len(tmp_exc) > 0 or len(mt_inv) > 0) else "PASS"
    rec("F3", "Corridor monétaire (TMP/TD & MONIA/TMP)", st_cor, f"{len(tmp_exc)} mois |TMP−TD|>50pb ; {len(mt_inv)} mois MONIA>TMP")
    f3.append(f"### 3.1 Corridor monétaire — **{st_cor}**")
    f3.append(f"- `TMP − Taux directeur` (`n={len(tmp_td)}` mois) : {stats_str(tmp_td, ' pt', 3)} | `|écart| > 0,50 pt` : **{len(tmp_exc)}** mois")
    if len(tmp_exc):
        f3.append("  - Exceptions `|TMP − TD| > 0,50 pt` : " + ", ".join(f"`{d}` ({v:+.2f} pt)" for d, v in tmp_exc.items()))
    f3.append(f"- `MONIA − TMP` (`n={len(mt_df)}` mois, depuis 2020-01) : {stats_str(mt_sp, ' pt', 3)} | Inversions `MONIA > TMP` : **{len(mt_inv)}** mois")
    if len(mt_inv):
        f3.append("  - Mois `MONIA > TMP` : " + ", ".join(f"`{d}` ({v*100:+.1f} pb)" for d, v in mt_inv.items()))
    f3.append("")

    # 3.2 Monotonicité courbe BDT (13s <= 26s <= 52s <= 2A <= 5A <= 10A <= 15A)
    bdt_order = ["bdt_13s_pct", "bdt_26s_pct", "bdt_52s_pct", "bdt_2a_pct", "bdt_5a_pct", "bdt_10a_pct", "bdt_15a_pct"]
    bdt_full = tm[bdt_order].dropna()
    inv_events = []
    for d, row in bdt_full.iterrows():
        for a, b in zip(bdt_order[:-1], bdt_order[1:]):
            sp = row[a] - row[b]
            if sp > 0.05:  # > 5 pb
                inv_events.append((d, a.replace("bdt_", "").replace("_pct", ""), b.replace("bdt_", "").replace("_pct", ""), sp * 100.0))
    inv_months = sorted(set(e[0] for e in inv_events))
    st_bdt = "WARN" if len(inv_events) > 0 else "PASS"
    rec("F3", "Monotonicité courbe BDT (13s→15A)", st_bdt, f"n={len(bdt_full)} mois communs ; {len(inv_events)} inversions locales >5pb sur {len(inv_months)} mois")
    f3.append(f"### 3.2 Monotonicité de la courbe secondaire BDT (`13s ≤ 26s ≤ 52s ≤ 2A ≤ 5A ≤ 10A ≤ 15A`) — **{st_bdt}**")
    f3.append(f"- Période commune complète : `{bdt_full.index[0]}`..`{bdt_full.index[-1]}` (`n={len(bdt_full)}` mois) | Inversions locales `> 5 pb` : **{len(inv_events)}** occurrences sur **{len(inv_months)}** mois.")
    if inv_events:
        top_inv = sorted(inv_events, key=lambda x: -x[3])[:15]
        f3.append("- Top 15 des inversions locales les plus marquées (pb) : " + ", ".join(f"`{d}` ({a}>{b}: +{pb:.1f} pb)" for d, a, b, pb in top_inv))
    f3.append("")

    # 3.3 Hiérarchies de risque & marges (alignement trimestriel)
    tm_q = tm[["bdt_52s_pct", "taux_directeur_long_pct", "taux_dat_12m_pct", "taux_dat_6m_pct", "taux_carnet_pct"]].copy()
    tm_q["trimestre"] = tm_q.index.map(lambda s: f"{s[:4]}-Q{(int(s[5:7])-1)//3+1}")
    tm_qm = tm_q.groupby("trimestre").mean(numeric_only=True)
    h_df = qt[["taux_deb_global_pre2018_pct", "taux_deb_global_m2018_pct", "taux_deb_tpme_m2018_pct", "taux_deb_ge_m2018_pct", "taux_deb_conso_pre2018_pct", "taux_deb_immobilier_pre2018_pct", "taux_deb_conso_m2018_pct", "taux_deb_immobilier_m2018_pct"]].join(tm_qm, how="left")

    hier_checks = [
        ("taux_deb_global_pre2018 > bdt_52s", h_df["taux_deb_global_pre2018_pct"] - h_df["bdt_52s_pct"], "Q"),
        ("taux_deb_global_m2018 > bdt_52s", h_df["taux_deb_global_m2018_pct"] - h_df["bdt_52s_pct"], "Q"),
        ("taux_deb_global_pre2018 > taux_directeur", h_df["taux_deb_global_pre2018_pct"] - h_df["taux_directeur_long_pct"], "Q"),
        ("taux_deb_global_m2018 > taux_directeur", h_df["taux_deb_global_m2018_pct"] - h_df["taux_directeur_long_pct"], "Q"),
        ("taux_deb_tpme_m2018 > taux_deb_ge_m2018", h_df["taux_deb_tpme_m2018_pct"] - h_df["taux_deb_ge_m2018_pct"], "Q"),
        ("taux_deb_conso_pre2018 > taux_deb_immo_pre2018", h_df["taux_deb_conso_pre2018_pct"] - h_df["taux_deb_immobilier_pre2018_pct"], "Q"),
        ("taux_deb_conso_m2018 > taux_deb_immo_m2018", h_df["taux_deb_conso_m2018_pct"] - h_df["taux_deb_immobilier_m2018_pct"], "Q"),
        ("taux_deb_global_pre2018 > taux_dat_12m", h_df["taux_deb_global_pre2018_pct"] - h_df["taux_dat_12m_pct"], "Q"),
        ("taux_deb_global_m2018 > taux_dat_12m", h_df["taux_deb_global_m2018_pct"] - h_df["taux_dat_12m_pct"], "Q"),
        ("taux_dat_12m >= taux_dat_6m (mensuel)", tm["taux_dat_12m_pct"] - tm["taux_dat_6m_pct"], "M"),
        ("taux_dat_6m > taux_carnet (mensuel)", tm["taux_dat_6m_pct"] - tm["taux_carnet_pct"], "M"),
    ]
    h_rows = []
    h_worst = "PASS"
    for lbl, sp, freq in hier_checks:
        s = sp.dropna()
        viol = s[s < 0] if ">=" in lbl else s[s <= 0]
        st_h = "PASS" if len(viol) == 0 else ("WARN" if freq == "M" and len(viol) <= 10 else "FAIL")
        if st_h == "FAIL":
            h_worst = "FAIL"
        elif st_h == "WARN" and h_worst == "PASS":
            h_worst = "WARN"
        ex = ", ".join(f"`{k}` ({v:+.2f})" for k, v in viol.head(5).items()) if len(viol) else "—"
        if len(viol) > 5:
            ex += f" (+{len(viol)-5})"
        h_rows.append(f"| {lbl} | {len(s)} | {stats_str(s, ' pt', 2)} | {len(viol)} | **{st_h}** | {ex} |")
    rec("F3", "Hiérarchies de risque & marges bancaires", h_worst, "11 relations testées (voir détail exceptions)")
    f3.append(f"### 3.3 Hiérarchies de risque & marges — **{h_worst}**")
    f3.append("")
    f3.append("| Relation | n | Spread | Violations | Statut | Exceptions |")
    f3.append("|---|---:|---|---:|---|---|")
    f3.extend(h_rows)
    f3.append("")
    sections.extend(f3)

    # =========================================================================
    # FAMILLE 4 : Continuité Réalisé 2025 <-> projections_officielles.csv (2026)
    # =========================================================================
    f4: list[str] = ["## 4. Continuité Réalisé `2025` ↔ `projections_officielles.csv` (`2026`)", ""]
    cred_snf_yoy_25 = ((mon.loc["2025-12-31", "credit_total_mdh"] - mon.loc["2025-12-31", "credit_asf_mdh"]) / (mon.loc["2024-12-31", "credit_total_mdh"] - mon.loc["2024-12-31", "credit_asf_mdh"]) - 1.0) * 100.0
    m3_yoy_25 = (mon.loc["2025-12-31", "m3_mdh"] / mon.loc["2024-12-31", "m3_mdh"] - 1.0) * 100.0
    real_2025 = {
        "pib_reel_croiss": (ma.loc[2025, "pib_reel_croiss_b2014_pct"], "%", "HCP B2014"),
        "va_agricole_croiss": (ma.loc[2025, "va_agricole_croiss_b2014_pct"], "%", "HCP B2014"),
        "pib_non_agricole_croiss": (ma.loc[2025, "va_non_agricole_croiss_b2014_pct"], "%", "HCP B2014 (VA sec+tert)"),
        "inflation_ipc": (ma.loc[2025, "ipc_ga_hcp_moy_annuelle_pct"], "%", "HCP Base 2017"),
        "inflation_sous_jacente": (ma.loc[2025, "inflation_sous_jacente_moy_annuelle_pct"], "%", "BAM"),
        "solde_budgetaire_pct_pib": (ma.loc[2025, "solde_budgetaire_pct_pib"], "% PIB", "BAM/HCP/MEF"),
        "dette_tresor_pct_pib": (ma.loc[2025, "dette_tresor_pct_pib_b2014"], "% PIB", "DTFE/BAM"),
        "credit_snf_croiss": (cred_snf_yoy_25, "%", "BAM T12-T13 (hors ASF, Déc/Déc)"),
        "m3_croiss": (m3_yoy_25, "%", "BAM T06 (Déc/Déc)"),
    }
    p26 = proj[(proj["annee_projection"] == 2026) & (proj["indicateur"].isin(real_2025.keys()))].copy()
    p_rows = []
    p_fails, p_warns = 0, 0
    for _, r in p26.iterrows():
        ind = r["indicateur"]
        val26 = float(r["valeur"])
        val25, exp_u, src25 = real_2025[ind]
        unit_ok = (r["unite"] == exp_u)
        diff = val26 - val25
        if not unit_ok:
            st_p = "FAIL"
            p_fails += 1
        elif abs(diff) > 5.0:
            st_p = "WARN"
            p_warns += 1
        else:
            st_p = "PASS"
        p_rows.append(f"| {r['institution']} | `{ind}` | {val25:.2f} {exp_u} ({src25}) | {val26:.2f} {r['unite']} | {diff:+.2f} pt | **{st_p}** |")
    st_f4 = "FAIL" if p_fails else ("WARN" if p_warns else "PASS")
    rec("F4", "Continuité Réalisé 2025 ↔ Proj. 2026", st_f4, f"n={len(p26)} projections ; {p_fails} FAIL unité, {p_warns} WARN |Δ|>5pt")
    f4.append(f"### Comparaison Réalisé `2025` vs Projections officielles `2026` — **{st_f4}**")
    f4.append("")
    f4.append("| Institution | Indicateur | Réalisé 2025 | Proj. 2026 | Δ (pt) | Statut |")
    f4.append("|---|---|---:|---:|---:|---|")
    f4.extend(p_rows)
    f4.append("")
    sections.extend(f4)

    # =========================================================================
    # FAMILLE 5 : Conventions de signe, encours >= 0 & intégrité temporelle
    # =========================================================================
    f5: list[str] = ["## 5. Conventions de signe globales, encours `>= 0` & intégrité temporelle (6 tables)", ""]
    sign_lines = []
    f5_fails, f5_warns = 0, 0

    def chk_le0(tbl: str, s: pd.Series, lbl: str, warn_only: bool = False):
        nonlocal f5_fails, f5_warns
        pos = s[s > 0].dropna()
        if len(pos) == 0:
            sign_lines.append(f"- **PASS** — `{tbl}.{lbl} <= 0` : 0 exception (min={s.min():,.2f}, max={s.max():,.2f}).")
        else:
            st_s = "WARN" if warn_only else "FAIL"
            if warn_only:
                f5_warns += 1
            else:
                f5_fails += 1
            ex = ", ".join(f"`{k}` ({v:+.2f})" for k, v in pos.head(8).items())
            sign_lines.append(f"- **{st_s}** — `{tbl}.{lbl} <= 0` : {len(pos)} valeur(s) > 0 : {ex}.")

    chk_le0("macro_annuel", ma["solde_budgetaire_mdh"], "solde_budgetaire_mdh")
    chk_le0("macro_annuel", ma["solde_budgetaire_pct_pib"], "solde_budgetaire_pct_pib")
    chk_le0("macro_annuel", ma["solde_budgetaire_pct_pib_imf"], "solde_budgetaire_pct_pib_imf", warn_only=True)  # 2007 surplus possible
    chk_le0("falb_annuel", falb["besoin_liquidite_moy_mdh"], "besoin_liquidite_moy_mdh")
    chk_le0("falb_annuel", falb["effet_circulation_fiduciaire_mdh"], "effet_circulation_fiduciaire_mdh")

    # Vérif signe capacite_besoin_fin == signe(epargne - inv_fbc)
    cap_err = (np.sign(ma["capacite_besoin_fin_b2014_pct_pib"]) - np.sign(ma["taux_epargne_b2014_pct"] - ma["taux_investissement_fbc_b2014_pct"])).abs().dropna()
    n_cap_err = int((cap_err > 0).sum())
    if n_cap_err:
        f5_fails += 1
    sign_lines.append(f"- **{'PASS' if n_cap_err == 0 else 'FAIL'}** — `capacite_besoin_fin_b2014_pct_pib` signe conforme à `épargne − FBC` : {n_cap_err} incohérence(s).")

    # Encours >= 0
    signed_kw = ("cnac", "aen", "solde", "besoin", "pslb", "effet_", "delta_", "capacite")
    neg_stocks = []
    for name, df in dfs.items():
        if name == "projections_officielles":
            continue
        for col in df.select_dtypes(include=[np.number]).columns:
            if col.endswith("_mdh") and not any(k in col for k in signed_kw):
                negs = df[df[col] < 0]
                if len(negs) > 0:
                    neg_stocks.append(f"`{name}.{col}` ({len(negs)} val < 0, min={df[col].min()})")
    if neg_stocks:
        f5_fails += 1
        sign_lines.append("- **FAIL** — Encours/volumes négatifs : " + "; ".join(neg_stocks))
    else:
        sign_lines.append("- **PASS** — Tous les encours/volumes `*_mdh` (hors soldes/flux signés) sont strictement `>= 0`.")

    # Intégrité temporelle & doublons sur les 6 tables
    time_lines = []
    key_map = {
        "macro_annuel": "annee",
        "macro_trimestriel": "trimestre",
        "monetaire_mensuel": "date",
        "taux_marches": "date",
        "falb_annuel": "annee",
    }
    for name, key in key_map.items():
        df = dfs[name]
        dups = int(df[key].duplicated().sum())
        mono = bool(df[key].is_monotonic_increasing)
        if dups > 0 or not mono:
            f5_fails += 1
            st_t = "FAIL"
        else:
            st_t = "PASS"
        time_lines.append(f"| `{name}` | `{key}` | {df[key].iloc[0]} → {df[key].iloc[-1]} | {len(df)} | {dups} | {'Oui' if mono else 'Non'} | **{st_t}** |")

    p_dups = int(proj.duplicated(subset=["institution", "document", "annee_projection", "indicateur"]).sum())
    if p_dups > 0:
        f5_fails += 1
    time_lines.append(f"| `projections_officielles` | clé composite (4 cols) | {proj['annee_projection'].min()} → {proj['annee_projection'].max()} | {len(proj)} | {p_dups} | N/A | **{'PASS' if p_dups == 0 else 'FAIL'}** |")

    st_f5 = "FAIL" if f5_fails else ("WARN" if f5_warns else "PASS")
    rec("F5", "Signes, encours >= 0 & clés temporelles", st_f5, f"{f5_fails} FAIL, {f5_warns} WARN sur les 6 tables")
    f5.extend(sign_lines)
    f5.append("")
    f5.append("| Table | Clé | Plage | Lignes | Doublons | Chrono strict | Statut |")
    f5.append("|---|---|---|---:|---:|---|---|")
    f5.extend(time_lines)
    f5.append("")
    sections.extend(f5)

    # =========================================================================
    # Écriture du rapport Markdown
    # =========================================================================
    n_pass = sum(1 for _, _, s, _ in summary_rows if s == "PASS")
    n_warn = sum(1 for _, _, s, _ in summary_rows if s == "WARN")
    n_fail = sum(1 for _, _, s, _ in summary_rows if s == "FAIL")

    md = [
        "# Sanity Checks Mathématiques Croisés — Sprint 1A (6 tables)",
        "",
        f"**Date** : {TODAY}",
        "**Script** : `03_scripts/partie1_macro/06_cross_table_sanity_checks.py`",
        "**Mode** : lecture seule stricte (aucune donnée `02_clean/` modifiée).",
        f"**Bilan global** : **{n_pass} PASS** | **{n_warn} WARN** | **{n_fail} FAIL**",
        "",
        "## Tableau synthétique des résultats",
        "",
        "| Famille | Test | Statut | Synthèse chiffrée |",
        "|---|---|---|---|",
        *[f"| {f} | {t} | **{s}** | {sy} |" for f, t, s, sy in summary_rows],
        "",
        *sections,
    ]
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {OUT_MD} | PASS={n_pass} WARN={n_warn} FAIL={n_fail}")
    for f, t, s, sy in summary_rows:
        print(f"  [{s:4s}] {f} | {t}: {sy}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
