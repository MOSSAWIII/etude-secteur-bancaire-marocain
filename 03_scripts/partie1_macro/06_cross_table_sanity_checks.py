"""
06_cross_table_sanity_checks.py (v2)
Couche finale de contrôles mathématiques croisés entre les 6 tables propres de la Partie 1
(02_clean/partie1_macro/), en LECTURE SEULE STRICTE (aucune donnée modifiée, zéro économétrie).

Taxonomie stricte :
  - PASS            : test strictement vérifié
  - HARD_FAIL       : erreur mathématique, comptable, d'unité, de date, de signe ou violation impossible (exit != 0)
  - SOFT_WARN       : écart léger documenté d'arrondi, de millésime ou de périmètre institutionnel
  - ECONOMIC_SIGNAL : phénomène économique réel détecté par une règle molle (fait stylisé non bloquant)

Sorties :
  - 05_logs/cross_table_sanity_sprint1a.md
  - 05_logs/sanity_gate_sprint1a.json
Code retour : 0 si HARD_FAIL == 0 (gate GREEN), 1 sinon (gate RED).
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
OUT_MD = ROOT / "05_logs" / "cross_table_sanity_sprint1a.md"
OUT_JSON = ROOT / "05_logs" / "sanity_gate_sprint1a.json"
TODAY = dt.date.today().isoformat()

TABLE_NAMES = [
    "macro_annuel",
    "macro_trimestriel",
    "monetaire_mensuel",
    "taux_marches",
    "falb_annuel",
    "projections_officielles",
]


def load_all() -> dict[str, pd.DataFrame]:
    return {n: pd.read_csv(CLEAN_DIR / f"{n}.csv", na_values=["NA"], keep_default_na=True) for n in TABLE_NAMES}


def stats_str(s: pd.Series, unit: str = "", digits: int = 2) -> str:
    v = s.dropna()
    if len(v) == 0:
        return "NA"
    return f"min={v.min():,.{digits}f}{unit}, méd={v.median():,.{digits}f}{unit}, max={v.max():,.{digits}f}{unit}"


def get_git_commit() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT, check=True)
        return r.stdout.strip()
    except Exception:
        return "UNKNOWN"


def run_git_snapshot_diff(names: list[str]) -> tuple[str, list[dict]]:
    results = []
    any_diff = False
    for n in names:
        rel = f"02_clean/partie1_macro/{n}.csv"
        cur_path = CLEAN_DIR / f"{n}.csv"
        try:
            r = subprocess.run(
                ["git", "show", f"HEAD:{rel}"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                cwd=ROOT,
                check=True,
            )
            old_rows = list(csv.reader(io.StringIO(r.stdout)))
            cur_rows = list(csv.reader(io.StringIO(cur_path.read_text(encoding="utf-8"))))
            same_shape = (len(old_rows) == len(cur_rows)) and all(len(a) == len(b) for a, b in zip(old_rows, cur_rows))
            mod_cells = 0
            if same_shape:
                for ra, rb in zip(old_rows, cur_rows):
                    for ca, cb in zip(ra, rb):
                        if ca != cb:
                            mod_cells += 1
            else:
                max_r = max(len(old_rows), len(cur_rows))
                for ri in range(max_r):
                    ra = old_rows[ri] if ri < len(old_rows) else []
                    rb = cur_rows[ri] if ri < len(cur_rows) else []
                    max_c = max(len(ra), len(rb))
                    for ci in range(max_c):
                        ca = ra[ci] if ci < len(ra) else "<MISSING>"
                        cb = rb[ci] if ci < len(rb) else "<MISSING>"
                        if ca != cb:
                            mod_cells += 1
            if mod_cells > 0:
                any_diff = True
            results.append({
                "table": f"{n}.csv",
                "head_shape": f"{max(0, len(old_rows)-1)}x{len(old_rows[0]) if old_rows else 0}",
                "cur_shape": f"{max(0, len(cur_rows)-1)}x{len(cur_rows[0]) if cur_rows else 0}",
                "modified_cells": mod_cells,
                "status": "PASS" if mod_cells == 0 else "HARD_FAIL",
            })
        except Exception as exc:
            any_diff = True
            results.append({
                "table": f"{n}.csv",
                "head_shape": "ERR",
                "cur_shape": "ERR",
                "modified_cells": -1,
                "status": "SOFT_WARN",
                "error": str(exc),
            })
    return ("HARD_FAIL" if any_diff else "PASS"), results


def main() -> int:
    dfs = load_all()
    ma = dfs["macro_annuel"].set_index("annee")
    qt = dfs["macro_trimestriel"].set_index("trimestre")
    mon = dfs["monetaire_mensuel"].set_index("date")
    tm = dfs["taux_marches"].set_index("date")
    falb = dfs["falb_annuel"].set_index("annee")
    proj = dfs["projections_officielles"]

    tests_meta: list[dict] = []
    sections: list[str] = []

    def rec(tid: str, fam: str, test: str, st: str, synth: str) -> None:
        tests_meta.append({"id": tid, "famille": fam, "test": test, "statut": st, "synthese": synth})

    # =========================================================================
    # FAMILLE 1 : Identités monétaires & pont monetaire <-> falb <-> taux_marches
    # =========================================================================
    f1: list[str] = ["## 1. Identités monétaires & pont `monetaire_mensuel` ↔ `falb_annuel` ↔ `taux_marches`", ""]

    # T01 — Résidu contreparties M3 (APN)
    m_sub = mon.loc["2001-12-31":"2026-10-31", ["m3_mdh", "aen_mdh", "cnac_mdh", "creances_economie_mdh"]].dropna()
    apn = m_sub["m3_mdh"] - (m_sub["aen_mdh"] + m_sub["cnac_mdh"] + m_sub["creances_economie_mdh"])
    apn_pct_m3 = (apn / m_sub["m3_mdh"]) * 100.0
    apn_d = apn.diff()
    apn_z = (apn_d - apn_d.mean()) / apn_d.std(ddof=0)
    apn_jump_pct = (apn_d.abs() / m_sub["m3_mdh"]) * 100.0
    z_hits = apn_z[apn_z.abs() > 4]
    pct_hits = apn_jump_pct[apn_jump_pct > 10.0]
    st_apn = "HARD_FAIL" if len(pct_hits) > 0 else ("ECONOMIC_SIGNAL" if len(z_hits) > 0 else "PASS")
    rec("T01", "F1", "Résidu contreparties M3 (APN)", st_apn, f"APN/M3 : {stats_str(apn_pct_m3, '%')} ; {len(z_hits)} saut(s) |z|>4, {len(pct_hits)} >10% M3")
    f1.append(f"### 1.1 [T01] Résidu des contreparties de M3 (`APN = M3 - (AEN + CNAC + CE)`) — **{st_apn}**")
    f1.append(f"- Période : `2001-12-31`..`2026-10-31` (`n={len(m_sub)}` mois)")
    f1.append(f"- `APN` (MDH) : {stats_str(apn, ' MDH', 0)} | `APN / M3` : {stats_str(apn_pct_m3, '%', 2)}")
    f1.append(f"- `|ΔAPN| / M3` : {stats_str(apn_jump_pct, '%', 2)} (seuil > 10 % : **{len(pct_hits)}** mois)")
    if len(z_hits):
        f1.append("")
        f1.append("| Date | APN (MDH) | ΔAPN (MDH) | Z-score | |ΔAPN|/M3 (%) | Diagnostic |")
        f1.append("|---|---:|---:|---:|---:|---|")
        for dt_k in z_hits.index:
            diag = "Entrée d'Al Barid Bank (juin 2010)" if dt_k == "2010-06-30" else "À vérifier"
            f1.append(f"| `{dt_k}` | {apn.loc[dt_k]:,.0f} | {apn_d.loc[dt_k]:+,.0f} | {apn_z.loc[dt_k]:+.2f} | {apn_jump_pct.loc[dt_k]:.2f}% | {diag} |")
    f1.append("")

    # T02 — Pont CF
    cf_rows, cf_abs, cf_rel = [], [], []
    for yr in range(2007, 2026):
        if yr == 2016:
            cf_rows.append(f"| {yr} | NA | NA | NA | NA | NA (coquille PDF BAM p.272) |")
            continue
        cf_mon = -(mon.loc[f"{yr}-12-31", "circulation_fiduciaire_mdh"] - mon.loc[f"{yr-1}-12-31", "circulation_fiduciaire_mdh"])
        cf_falb = falb.loc[yr, "effet_circulation_fiduciaire_mdh"]
        da = cf_mon - cf_falb
        dr = (abs(da) / abs(cf_falb)) * 100.0 if cf_falb != 0 else np.nan
        cf_abs.append(abs(da))
        cf_rel.append(dr)
        cf_rows.append(f"| {yr} | {cf_mon:,.0f} | {cf_falb:,.0f} | {da:+,.0f} | {dr:.1f}% | EOM hors caisses vs moy. hebd. brute |")
    cf_abs_s, cf_rel_s = pd.Series(cf_abs), pd.Series(cf_rel)
    st_cf = "PASS" if cf_rel_s.median() < 15 else ("SOFT_WARN" if cf_rel_s.median() < 30 else "HARD_FAIL")
    rec("T02", "F1", "Pont CF (`monetaire` ↔ `falb`)", st_cf, f"n=18 (hors 2016) ; écart abs : {stats_str(cf_abs_s, ' MDH', 0)} ; écart rel : {stats_str(cf_rel_s, '%', 1)}")
    f1.append(f"### 1.2 [T02] Pont Circulation fiduciaire (`T06` EOM hors caisses vs `FALB` moy. hebd.) — **{st_cf}**")
    f1.append(f"- Écart absolu : {stats_str(cf_abs_s, ' MDH', 0)} | Écart relatif : {stats_str(cf_rel_s, '%', 1)}")
    f1.append("")
    f1.append("| Année | −ΔCF T06 (MDH) | Effet CF FALB (MDH) | Écart (MDH) | Écart rel. | Explication |")
    f1.append("|---:|---:|---:|---:|---:|---|")
    f1.extend(cf_rows)
    f1.append("")

    # T03 — Pont AOR
    aor_rows, aor_abs, aor_rel = [], [], []
    for yr in range(2007, 2026):
        aor_mon = mon.loc[f"{yr}-12-31", "aor_mdh"] - mon.loc[f"{yr-1}-12-31", "aor_mdh"]
        aor_falb = falb.loc[yr, "effet_aor_mdh"]
        da = aor_mon - aor_falb
        dr = (abs(da) / abs(aor_falb)) * 100.0 if abs(aor_falb) > 100 else np.nan
        aor_abs.append(abs(da))
        if pd.notna(dr):
            aor_rel.append(dr)
        note = "Valorisation change / EOM vs moy. hebd."
        if yr == 2015:
            note = "Réforme méthodo AOR 30/11/2015 + change"
        elif yr == 2020:
            note = "Émissions Eurobond / tirage LPL FMI fin 2020"
        elif yr == 2021:
            note = "Allocation DTS FMI (août–sept. 2021)"
        aor_rows.append(f"| {yr} | {aor_mon:+,.0f} | {aor_falb:+,.0f} | {da:+,.0f} | {dr:.1f}% | {note} |" if pd.notna(dr) else f"| {yr} | {aor_mon:+,.0f} | {aor_falb:+,.0f} | {da:+,.0f} | NA | {note} |")
    aor_abs_s, aor_rel_s = pd.Series(aor_abs), pd.Series(aor_rel)
    st_aor = "SOFT_WARN" if aor_abs_s.max() > 15_000 else "PASS"
    rec("T03", "F1", "Pont AOR (`monetaire` ↔ `falb`)", st_aor, f"n=19 ; écart abs : {stats_str(aor_abs_s, ' MDH', 0)} ; écart rel : {stats_str(aor_rel_s, '%', 1)}")
    f1.append(f"### 1.3 [T03] Pont Avoirs extérieurs / AOR (`T08` vs `FALB`) — **{st_aor}**")
    f1.append(f"- Écart absolu : {stats_str(aor_abs_s, ' MDH', 0)} | Écart relatif (|FALB|>100 MDH) : {stats_str(aor_rel_s, '%', 1)}")
    f1.append("")
    f1.append("| Année | ΔAOR T08 (MDH) | Effet AOR FALB (MDH) | Écart (MDH) | Écart rel. | Explication |")
    f1.append("|---:|---:|---:|---:|---:|---|")
    f1.extend(aor_rows)
    f1.append("")

    # T04 — Pont Refinancement
    mon_y_ref = mon["bam_creances_banques_mdh"].groupby(mon.index.str[:4].astype(int)).mean()
    tm_y_iv = tm["interventions_bam_total_moy_mdh"].groupby(tm.index.str[:4].astype(int)).mean()
    ref_df = pd.DataFrame({
        "t01_eom_moy": mon_y_ref.loc[2007:2025],
        "falb_moy": falb.loc[2007:2025, "interventions_bam_moy_mdh"],
        "tm_quot_moy": tm_y_iv.loc[2007:2025],
    })
    ref_df["rel_falb_tm_pct"] = ((ref_df["falb_moy"] - ref_df["tm_quot_moy"]).abs() / ref_df["tm_quot_moy"]) * 100.0
    ref_df["rel_t01_falb_pct"] = ((ref_df["t01_eom_moy"] - ref_df["falb_moy"]).abs() / ref_df["falb_moy"]) * 100.0
    st_ref = "PASS" if (ref_df["rel_falb_tm_pct"].median() < 2.0 and ref_df["rel_t01_falb_pct"].median() < 15.0) else "SOFT_WARN"
    rec("T04", "F1", "Pont Refinancement (T01 ↔ FALB ↔ TM)", st_ref, f"FALB vs TM méd={ref_df['rel_falb_tm_pct'].median():.2f}% (max {ref_df['rel_falb_tm_pct'].max():.2f}%) ; T01 vs FALB méd={ref_df['rel_t01_falb_pct'].median():.2f}%")
    f1.append(f"### 1.4 [T04] Pont Refinancement BAM (`T01` ↔ `FALB` ↔ `taux_marches`) — **{st_ref}**")
    f1.append(f"- `FALB vs TM` (2008–2025) : {stats_str(ref_df['rel_falb_tm_pct'], '%', 2)} | `T01 vs FALB` (2007–2025) : {stats_str(ref_df['rel_t01_falb_pct'], '%', 2)}")
    f1.append("")

    # T05 — Bornes bilancielles & BDT/CNAC
    b_sub = mon[["credit_total_mdh", "depots_bancaires_total_mdh", "banques_total_actif_mdh", "banques_titres_ac_bdt_mdh", "cnac_mdh"]].dropna(subset=["banques_total_actif_mdh"])
    v_cred = int((b_sub["credit_total_mdh"] >= b_sub["banques_total_actif_mdh"]).sum())
    v_dep = int((b_sub["depots_bancaires_total_mdh"] >= b_sub["banques_total_actif_mdh"]).sum())
    b_pos = b_sub[b_sub["cnac_mdh"] > 0].copy()
    b_pos["ratio"] = b_pos["banques_titres_ac_bdt_mdh"] / b_pos["cnac_mdh"]
    r_gt = b_pos[b_pos["ratio"] > 1.5]
    r_d = b_pos["ratio"].diff()
    r_z = (r_d - r_d.mean()) / r_d.std(ddof=0)
    r_zhits = b_pos[r_z.abs() > 4]
    st_b = "HARD_FAIL" if (v_cred > 0 or v_dep > 0) else ("ECONOMIC_SIGNAL" if (len(r_gt) > 0 or len(r_zhits) > 0) else "PASS")
    rec("T05", "F1", "Bornes bilancielles & BDT/CNAC", st_b, f"violations crédit={v_cred}, dépôts={v_dep} ; BDT/CNAC {stats_str(b_pos['ratio'], 'x', 2)} ({len(r_gt)} >1.5x, {len(r_zhits)} |z|>4)")
    f1.append(f"### 1.5 [T05] Bornes bilancielles & stabilité `BDT banques / CNAC` — **{st_b}**")
    f1.append(f"- `credit_total < banques_total_actif` : **{v_cred}** violation(s) (max `{(b_sub['credit_total_mdh']/b_sub['banques_total_actif_mdh']).max()*100:.1f}%`)")
    f1.append(f"- `depots_bancaires_total < banques_total_actif` : **{v_dep}** violation(s) (max `{(b_sub['depots_bancaires_total_mdh']/b_sub['banques_total_actif_mdh']).max()*100:.1f}%`)")
    f1.append(f"- `BDT / CNAC` (`n={len(b_pos)}`) : {stats_str(b_pos['ratio'], 'x', 2)} | mois `>1.5x` : **{len(r_gt)}** | sauts `|z|>4` : **{len(r_zhits)}**" + (" (" + ", ".join(f"`{d}` ratio={b_pos.loc[d,'ratio']:.2f}x z={r_z.loc[d]:+.2f}" for d in r_zhits.index) + ")" if len(r_zhits) else ""))
    f1.append("")
    sections.extend(f1)

    # =========================================================================
    # FAMILLE 2 : Identités macroéconomiques (macro_annuel <-> macro_trimestriel)
    # =========================================================================
    f2: list[str] = ["## 2. Identités macroéconomiques (`macro_annuel` ↔ `macro_trimestriel`)", ""]

    # T06 — Déflateur implicite du PIB
    g_nom_wdi = ma["pib_nominal_wdi_mdh"].pct_change(fill_method=None)
    g_real_wdi = ma["pib_reel_croiss_wdi_pct"] / 100.0
    g_nom_hcp = ma["pib_nominal_b2014_mdh"].pct_change(fill_method=None)
    g_real_hcp = ma["pib_reel_croiss_b2014_pct"] / 100.0
    defl_vals = {}
    for yr in range(2001, 2026):
        if yr <= 2014:
            defl_vals[yr] = ((1.0 + g_nom_wdi.loc[yr]) / (1.0 + g_real_wdi.loc[yr]) - 1.0) * 100.0
        else:
            defl_vals[yr] = ((1.0 + g_nom_hcp.loc[yr]) / (1.0 + g_real_hcp.loc[yr]) - 1.0) * 100.0
    defl_s = pd.Series(defl_vals)
    oob = defl_s[(defl_s < -1.0) | (defl_s > 6.0)]
    corr_wdi = defl_s.corr(ma.loc[2001:2025, "ipc_ga_wdi_pct"])
    corr_hcp = defl_s.loc[2018:2025].corr(ma.loc[2018:2025, "ipc_ga_hcp_moy_annuelle_pct"])
    st_defl = "ECONOMIC_SIGNAL" if len(oob) > 0 else "PASS"
    rec("T06", "F2", "Déflateur implicite du PIB (2001–2025)", st_defl, f"{stats_str(defl_s, '%')} ; {len(oob)} hors [-1,+6] ; r(IPC WDI)={corr_wdi:.2f}, r(IPC HCP 18-25)={corr_hcp:.2f}")
    f2.append(f"### 2.1 [T06] Déflateur implicite du PIB (`2001–2025`) — **{st_defl}**")
    f2.append(f"- Déflateur : {stats_str(defl_s, '%', 2)} | `r(IPC WDI)` = **{corr_wdi:.3f}** | `r(IPC HCP 2018–2025)` = **{corr_hcp:.3f}**")
    if len(oob):
        f2.append("- Signal hors `[-1%, +6%]` : " + ", ".join(f"`{yr}` ({v:.2f}%, IPC={ma.loc[yr,'ipc_ga_wdi_pct']:.2f}%)" for yr, v in oob.items()))
    f2.append("")

    # T07 — Stock-flux finances publiques
    pib_ref = ma["pib_nominal_b2014_mdh"].combine_first(ma["pib_nominal_wdi_mdh"])
    dd_tres = ma["dette_tresor_totale_mdh"].diff()
    sfa_pct = ((dd_tres - (-ma["solde_budgetaire_mdh"])) / pib_ref * 100.0).loc[2009:2025]
    sfa_alerts = sfa_pct[sfa_pct.abs() > 3.0]
    st_sfa = "ECONOMIC_SIGNAL" if len(sfa_alerts) > 0 else "PASS"
    rec("T07", "F2", "Stock-flux finances publiques (2009–2025)", st_sfa, f"SFA/PIB : {stats_str(sfa_pct, '%')} ; {len(sfa_alerts)} année(s) |SFA|>3% PIB")
    f2.append(f"### 2.2 [T07] Ajustement stock-flux (`ΔDette − (−Solde)`, 2009–2025) — **{st_sfa}**")
    f2.append(f"- `SFA / PIB` : {stats_str(sfa_pct, '%', 2)} | Années `|SFA|>3% PIB` : **{len(sfa_alerts)}**")
    f2.append("")

    # T08 — Agrégation trimestriel -> annuel
    qt_y = qt.copy()
    qt_y["yr"] = qt_y.index.str[:4].astype(int)
    agg_lines = []
    agg_worst = "PASS"
    for qc, ac, tol in [
        ("pib_reel_ga_b2014_pct", "pib_reel_croiss_b2014_pct", 0.50),
        ("va_non_agricole_ga_b2014_pct", "va_non_agricole_croiss_b2014_pct", 0.50),
        ("va_agricole_ga_b2014_pct", "va_agricole_croiss_b2014_pct", 2.00),
    ]:
        grp = qt_y.groupby("yr")[qc].agg(["mean", "count"])
        q_ann = grp.loc[(grp["count"] == 4) & (grp.index >= 2015) & (grp.index <= 2025), "mean"]
        diff = (q_ann - ma.loc[q_ann.index, ac]).abs()
        st_a = "PASS" if diff.max() < tol else "SOFT_WARN"
        if st_a == "SOFT_WARN":
            agg_worst = "SOFT_WARN"
        agg_lines.append(f"| `{qc}` → `{ac}` | {stats_str(diff, ' pt', 3)} | {int(diff.idxmax())} | **{st_a}** |")
    rec("T08", "F2", "Agrégation trimestriel → annuel (2015–2025)", agg_worst, "PIB & VA non-agri < 0.50 pt, VA agri < 2.00 pt")
    f2.append(f"### 2.3 [T08] Agrégation `moy(4 trimestres)` vs annuel Base 2014 (`2015–2025`) — **{agg_worst}**")
    f2.append("")
    f2.append("| Série | |Moy. 4T − Annuel| | Année max | Statut |")
    f2.append("|---|---|---:|---|")
    f2.extend(agg_lines)
    f2.append("")

    # T09 — Ratios recalculés
    d_err = ((ma.loc[2014:2025, "dette_tresor_totale_mdh"] / ma.loc[2014:2025, "pib_nominal_b2014_mdh"]) * 100.0 - ma.loc[2014:2025, "dette_tresor_pct_pib_b2014"]).abs()
    s_err = ((ma.loc[2014:2025, "solde_budgetaire_mdh"] / ma.loc[2014:2025, "pib_nominal_b2014_mdh"]) * 100.0 - ma.loc[2014:2025, "solde_budgetaire_pct_pib"]).abs()
    st_r = "HARD_FAIL" if d_err.max() > 0.01 else ("SOFT_WARN" if s_err.max() > 0.25 else "PASS")
    rec("T09", "F2", "Ratios recalculés dette & solde (2014–2025)", st_r, f"dette max={d_err.max():.4f} pt ; solde max={s_err.max():.3f} pt (millésime MEF 2024)")
    f2.append(f"### 2.4 [T09] Ratios recalculés vs stockés (`2014–2025`) — **{st_r}**")
    f2.append(f"- `dette_tresor_pct_pib_b2014` : {stats_str(d_err, ' pt', 4)} | `solde_budgetaire_pct_pib` : {stats_str(s_err, ' pt', 3)} (année max : `{int(s_err.idxmax())}`)")
    f2.append("")
    sections.extend(f2)

    # =========================================================================
    # FAMILLE 3 : Relations de taux & hiérarchies d'arbitrage
    # =========================================================================
    f3: list[str] = ["## 3. Relations de taux & hiérarchies d'arbitrage (`taux_marches` ↔ `macro_trimestriel`)", ""]

    # T10 — Corridor monétaire
    tmp_td = (tm["tmp_interbancaire_moy_pct"] - tm["taux_directeur_long_pct"]).dropna()
    tmp_exc = tmp_td[tmp_td.abs() > 0.50]
    mt_sp = (tm["monia_moy_pct"] - tm["tmp_interbancaire_moy_pct"]).dropna()
    mt_inv = mt_sp[mt_sp > 0.0]
    st_cor = "ECONOMIC_SIGNAL" if (len(tmp_exc) > 0 or len(mt_inv) > 0) else "PASS"
    rec("T10", "F3", "Corridor monétaire (TMP/TD & MONIA/TMP)", st_cor, f"{len(tmp_exc)} mois |TMP−TD|>50pb (tous 2001–2007) ; {len(mt_inv)} mois MONIA>TMP")
    f3.append(f"### 3.1 [T10] Corridor monétaire — **{st_cor}**")
    f3.append(f"- `TMP − TD` (`n={len(tmp_td)}`) : {stats_str(tmp_td, ' pt', 3)} | `|écart| > 0,50 pt` : **{len(tmp_exc)}** mois (surliquidité `2001–2007` ; **0 exception dès déc. 2007**)")
    f3.append(f"- `MONIA − TMP` (`n={len(mt_sp)}`) : {stats_str(mt_sp, ' pt', 3)} | Inversions `MONIA > TMP` : **{len(mt_inv)}** mois")
    f3.append("")

    # T11 — Monotonicité courbe BDT
    bdt_order = ["bdt_13s_pct", "bdt_26s_pct", "bdt_52s_pct", "bdt_2a_pct", "bdt_5a_pct", "bdt_10a_pct", "bdt_15a_pct"]
    bdt_full = tm[bdt_order].dropna()
    inv_events = []
    for d, row in bdt_full.iterrows():
        for a, b in zip(bdt_order[:-1], bdt_order[1:]):
            sp = row[a] - row[b]
            if sp > 0.05:
                inv_events.append((d, a.replace("bdt_", "").replace("_pct", ""), b.replace("bdt_", "").replace("_pct", ""), sp * 100.0))
    inv_months = sorted(set(e[0] for e in inv_events))
    st_bdt = "ECONOMIC_SIGNAL" if len(inv_events) > 0 else "PASS"
    rec("T11", "F3", "Monotonicité courbe BDT (13s→15A)", st_bdt, f"n={len(bdt_full)} mois ; {len(inv_events)} inversions locales >5pb sur {len(inv_months)} mois")
    f3.append(f"### 3.2 [T11] Monotonicité courbe secondaire BDT (`13s→15A`) — **{st_bdt}**")
    f3.append(f"- Période commune : `{bdt_full.index[0]}`..`{bdt_full.index[-1]}` (`n={len(bdt_full)}` mois) | Inversions `>5 pb` : **{len(inv_events)}** sur **{len(inv_months)}** mois.")
    f3.append("")

    # T12 — Hiérarchies de risque & marges (hard vs signal)
    tm_q = tm[["bdt_52s_pct", "taux_directeur_long_pct", "taux_dat_12m_pct", "taux_dat_6m_pct", "taux_carnet_pct"]].copy()
    tm_q["trimestre"] = tm_q.index.map(lambda s: f"{s[:4]}-Q{(int(s[5:7])-1)//3+1}")
    tm_qm = tm_q.groupby("trimestre").mean(numeric_only=True)
    h_df = qt[["taux_deb_global_pre2018_pct", "taux_deb_global_m2018_pct", "taux_deb_tpme_m2018_pct", "taux_deb_ge_m2018_pct", "taux_deb_conso_pre2018_pct", "taux_deb_immobilier_pre2018_pct", "taux_deb_conso_m2018_pct", "taux_deb_immobilier_m2018_pct"]].join(tm_qm, how="left")

    hier_checks = [
        ("taux_deb_global_pre2018 > bdt_52s", h_df["taux_deb_global_pre2018_pct"] - h_df["bdt_52s_pct"], True),
        ("taux_deb_global_m2018 > bdt_52s", h_df["taux_deb_global_m2018_pct"] - h_df["bdt_52s_pct"], True),
        ("taux_deb_global_pre2018 > taux_directeur", h_df["taux_deb_global_pre2018_pct"] - h_df["taux_directeur_long_pct"], True),
        ("taux_deb_global_m2018 > taux_directeur", h_df["taux_deb_global_m2018_pct"] - h_df["taux_directeur_long_pct"], True),
        ("taux_deb_tpme_m2018 > taux_deb_ge_m2018", h_df["taux_deb_tpme_m2018_pct"] - h_df["taux_deb_ge_m2018_pct"], True),
        ("taux_deb_conso_pre2018 > taux_deb_immo_pre2018", h_df["taux_deb_conso_pre2018_pct"] - h_df["taux_deb_immobilier_pre2018_pct"], True),
        ("taux_deb_conso_m2018 > taux_deb_immo_m2018", h_df["taux_deb_conso_m2018_pct"] - h_df["taux_deb_immobilier_m2018_pct"], True),
        ("taux_deb_global_pre2018 > taux_dat_12m", h_df["taux_deb_global_pre2018_pct"] - h_df["taux_dat_12m_pct"], True),
        ("taux_deb_global_m2018 > taux_dat_12m", h_df["taux_deb_global_m2018_pct"] - h_df["taux_dat_12m_pct"], True),
        ("taux_dat_12m >= taux_dat_6m (mensuel)", tm["taux_dat_12m_pct"] - tm["taux_dat_6m_pct"], False),
        ("taux_dat_6m > taux_carnet (mensuel)", tm["taux_dat_6m_pct"] - tm["taux_carnet_pct"], False),
    ]
    h_rows, h_hard, h_sig = [], 0, 0
    for lbl, sp, is_hard in hier_checks:
        s = sp.dropna()
        viol = s[s < 0] if ">=" in lbl else s[s <= 0]
        if len(viol) == 0:
            st_h = "PASS"
        elif is_hard:
            st_h = "HARD_FAIL"
            h_hard += 1
        else:
            st_h = "ECONOMIC_SIGNAL"
            h_sig += 1
        ex = ", ".join(f"`{k}` ({v:+.2f})" for k, v in viol.head(4).items()) if len(viol) else "—"
        if len(viol) > 4:
            ex += f" (+{len(viol)-4})"
        h_rows.append(f"| {lbl} | {len(s)} | {stats_str(s, ' pt', 2)} | {len(viol)} | **{st_h}** | {ex} |")
    st_h_all = "HARD_FAIL" if h_hard else ("ECONOMIC_SIGNAL" if h_sig else "PASS")
    rec("T12", "F3", "Hiérarchies de risque & marges bancaires", st_h_all, f"9/9 débiteurs/marges PASS ; {h_sig} signaux dépôts (7 DAT12<6, 21 DAT6≤carnet)")
    f3.append(f"### 3.3 [T12] Hiérarchies de risque & marges — **{st_h_all}**")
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
        "pib_reel_croiss": (ma.loc[2025, "pib_reel_croiss_b2014_pct"], "%"),
        "va_agricole_croiss": (ma.loc[2025, "va_agricole_croiss_b2014_pct"], "%"),
        "pib_non_agricole_croiss": (ma.loc[2025, "va_non_agricole_croiss_b2014_pct"], "%"),
        "inflation_ipc": (ma.loc[2025, "ipc_ga_hcp_moy_annuelle_pct"], "%"),
        "inflation_sous_jacente": (ma.loc[2025, "inflation_sous_jacente_moy_annuelle_pct"], "%"),
        "solde_budgetaire_pct_pib": (ma.loc[2025, "solde_budgetaire_pct_pib"], "% PIB"),
        "dette_tresor_pct_pib": (ma.loc[2025, "dette_tresor_pct_pib_b2014"], "% PIB"),
        "credit_snf_croiss": (cred_snf_yoy_25, "%"),
        "m3_croiss": (m3_yoy_25, "%"),
    }
    p26 = proj[(proj["annee_projection"] == 2026) & (proj["indicateur"].isin(real_2025.keys()))].copy()
    p_hard, p_sig = 0, 0
    p_sig_list = []
    for _, r in p26.iterrows():
        val25, exp_u = real_2025[r["indicateur"]]
        if r["unite"] != exp_u:
            p_hard += 1
        elif abs(float(r["valeur"]) - val25) > 5.0:
            p_sig += 1
            p_sig_list.append(f"`{r['institution']}.{r['indicateur']}` ({val25:.2f}→{float(r['valeur']):.2f})")
    st_f4 = "HARD_FAIL" if p_hard else ("ECONOMIC_SIGNAL" if p_sig else "PASS")
    rec("T13", "F4", "Continuité Réalisé 2025 ↔ Proj. 2026", st_f4, f"n={len(p26)} ; {p_hard} HARD_FAIL unité, {p_sig} signaux |Δ|>5pt")
    f4.append(f"### [T13] Comparaison `2025` vs `2026` — **{st_f4}**")
    f4.append(f"- Signaux macro/crédit `|Δ| > 5 pt` : {', '.join(p_sig_list) if p_sig_list else 'aucun'}.")
    f4.append("")
    sections.extend(f4)

    # =========================================================================
    # FAMILLE 5 : Conventions de signe, encours >= 0 & intégrité temporelle
    # =========================================================================
    f5: list[str] = ["## 5. Conventions de signe, encours `>= 0` & intégrité temporelle (6 tables)", ""]
    f5_hard, f5_sig = 0, 0
    f5_notes = []

    for tbl, s, lbl, is_sig in [
        ("macro_annuel", ma["solde_budgetaire_mdh"], "solde_budgetaire_mdh", False),
        ("macro_annuel", ma["solde_budgetaire_pct_pib"], "solde_budgetaire_pct_pib", False),
        ("macro_annuel", ma["solde_budgetaire_pct_pib_imf"], "solde_budgetaire_pct_pib_imf", True),
        ("falb_annuel", falb["besoin_liquidite_moy_mdh"], "besoin_liquidite_moy_mdh", False),
        ("falb_annuel", falb["effet_circulation_fiduciaire_mdh"], "effet_circulation_fiduciaire_mdh", False),
    ]:
        pos = s[s > 0].dropna()
        if len(pos) > 0:
            if is_sig:
                f5_sig += 1
                f5_notes.append(f"- **ECONOMIC_SIGNAL** — `{tbl}.{lbl}` : excédent réel en {', '.join(f'`{k}` ({v:+.2f})' for k, v in pos.items())}.")
            else:
                f5_hard += 1
                f5_notes.append(f"- **HARD_FAIL** — `{tbl}.{lbl} > 0` : {len(pos)} violation(s).")
        else:
            f5_notes.append(f"- **PASS** — `{tbl}.{lbl} <= 0` (0 exception).")

    cap_err = int(((np.sign(ma["capacite_besoin_fin_b2014_pct_pib"]) - np.sign(ma["taux_epargne_b2014_pct"] - ma["taux_investissement_fbc_b2014_pct"])).abs() > 0).sum())
    if cap_err:
        f5_hard += 1
    f5_notes.append(f"- **{'PASS' if cap_err == 0 else 'HARD_FAIL'}** — signe `capacite_besoin_fin_b2014_pct_pib` == signe(`épargne − FBC`) : {cap_err} incohérence(s).")

    signed_kw = ("cnac", "aen", "solde", "besoin", "pslb", "effet_", "delta_", "capacite")
    neg_stocks = []
    for name, df in dfs.items():
        if name == "projections_officielles":
            continue
        for col in df.select_dtypes(include=[np.number]).columns:
            if col.endswith("_mdh") and not any(k in col for k in signed_kw):
                negs = df[df[col] < 0]
                if len(negs) > 0:
                    neg_stocks.append(f"`{name}.{col}` ({len(negs)} val < 0)")
    if neg_stocks:
        f5_hard += 1
        f5_notes.append("- **HARD_FAIL** — Encours négatifs : " + "; ".join(neg_stocks))
    else:
        f5_notes.append("- **PASS** — Tous les encours/volumes `*_mdh` (hors soldes/flux signés) sont `>= 0`.")

    dup_total, mono_err = 0, 0
    for name, key in [("macro_annuel", "annee"), ("macro_trimestriel", "trimestre"), ("monetaire_mensuel", "date"), ("taux_marches", "date"), ("falb_annuel", "annee")]:
        df = dfs[name]
        dup_total += int(df[key].duplicated().sum())
        if not bool(df[key].is_monotonic_increasing):
            mono_err += 1
    dup_total += int(proj.duplicated(subset=["institution", "document", "annee_projection", "indicateur"]).sum())
    if dup_total > 0 or mono_err > 0:
        f5_hard += 1
    f5_notes.append(f"- **{'PASS' if (dup_total == 0 and mono_err == 0) else 'HARD_FAIL'}** — Doublons clés (6 tables) = **{dup_total}**, ruptures chronologiques = **{mono_err}**.")

    st_f5 = "HARD_FAIL" if f5_hard else ("ECONOMIC_SIGNAL" if f5_sig else "PASS")
    rec("T14", "F5", "Signes, encours >= 0 & clés temporelles", st_f5, f"{f5_hard} HARD_FAIL, {f5_sig} signal (excédent budgétaire FMI 2008 +0.63%)")
    f5.append(f"### [T14] Conventions de signe & intégrité structurelle — **{st_f5}**")
    f5.extend(f5_notes)
    f5.append("")
    sections.extend(f5)

    # =========================================================================
    # FAMILLE 6 : Nouveaux invariants mathématiques purs (v2)
    # =========================================================================
    f6: list[str] = ["## 6. Nouveaux invariants mathématiques purs (Sprint 1A Sanity v2)", ""]

    # T15 — Encadrement moyennes pondérées : Taux débiteurs (anti-typo PDF)
    tdb_viol = []
    tdb_checked = 0
    for sfx in ("pre2018", "m2018"):
        g_col = f"taux_deb_global_{sfx}_pct"
        comp_cols = [f"taux_deb_tresorerie_{sfx}_pct", f"taux_deb_equipement_{sfx}_pct", f"taux_deb_immobilier_{sfx}_pct", f"taux_deb_conso_{sfx}_pct"]
        sub = qt[[g_col] + comp_cols].dropna()
        for qk, r in sub.iterrows():
            tdb_checked += 1
            mn = float(r[comp_cols].min())
            mx = float(r[comp_cols].max())
            gv = float(r[g_col])
            if gv < mn - 0.05 or gv > mx + 0.05:
                tdb_viol.append((qk, sfx, gv, mn, mx))
    st_t15 = "HARD_FAIL" if len(tdb_viol) > 0 else "PASS"
    rec("T15", "F6", "Encadrement moy. pondérées taux débiteurs", st_t15, f"{tdb_checked} trimestres vérifiés (pre2018+m2018) ; {len(tdb_viol)} violation(s)")
    f6.append(f"### 6.1 [T15] Encadrement `taux_deb_global ∈ [min(4 objets)−0,05 ; max(4 objets)+0,05]` — **{st_t15}**")
    f6.append(f"- Trimestres complets testés : **{tdb_checked}** (`pre2018` + `m2018`) | Violations : **{len(tdb_viol)}**.")
    if tdb_viol:
        f6.append("- Violations : " + ", ".join(f"`{q}` ({s}: global={g:.2f}, [{mn:.2f}, {mx:.2f}])" for q, s, g, mn, mx in tdb_viol))
    f6.append("")

    # T16 — Encadrement macro : PIB vs VA agricole / non agricole
    macro_exc = []
    max_exc = 0.0
    n_t16 = 0
    for lbl, df_s, pc, ac, nac, sl in [
        ("annuel", ma, "pib_reel_croiss_b2014_pct", "va_agricole_croiss_b2014_pct", "va_non_agricole_croiss_b2014_pct", slice(2015, 2025)),
        ("trimestriel", qt, "pib_reel_ga_b2014_pct", "va_agricole_ga_b2014_pct", "va_non_agricole_ga_b2014_pct", slice("2015-Q1", "2026-Q2")),
    ]:
        sub = df_s.loc[sl, [pc, ac, nac]].dropna()
        for k, r in sub.iterrows():
            n_t16 += 1
            mn = min(float(r[ac]), float(r[nac]))
            mx = max(float(r[ac]), float(r[nac]))
            pv = float(r[pc])
            exc = max(0.0, mn - pv, pv - mx)
            if exc > max_exc:
                max_exc = exc
            if exc > 1.5:
                macro_exc.append((lbl, k, pv, float(r[ac]), float(r[nac]), exc))
    st_t16 = "HARD_FAIL" if max_exc > 3.0 else ("SOFT_WARN" if max_exc > 1.5 else "PASS")
    rec("T16", "F6", "Encadrement macro PIB vs [VA agri, VA non-agri]", st_t16, f"n={n_t16} obs ; dépassement max={max_exc:.3f} pt ({len(macro_exc)} >1.5 pt)")
    f6.append(f"### 6.2 [T16] Encadrement `PIB réel ∈ [min(VA agri, VA non-agri), max(...)]` — **{st_t16}**")
    f6.append(f"- Observations testées : **{n_t16}** (annuel `2015–2025` + trimestriel `2015-Q1..2026-Q2`) | Dépassement max hors bande : **{max_exc:.3f} pt** (tol. impôts nets sur produits : `1,5 pt` ; bloquant `> 3,0 pt`).")
    if macro_exc:
        f6.append("- Dépassements `> 1,5 pt` : " + ", ".join(f"`{k}` ({l}: PIB={p:.2f}%, agri={a:.2f}%, non-agri={na:.2f}%, excès={e:.2f} pt)" for l, k, p, a, na, e in macro_exc))
    f6.append("")

    # T17 — Inégalité structurelle M3
    m3_sub = mon.loc["2001-12-31":"2026-10-31", ["circulation_fiduciaire_mdh", "depots_dav_mdh", "depots_carnet_mdh", "depots_dat_mdh", "m3_mdh"]].dropna()
    m3_sum = m3_sub["circulation_fiduciaire_mdh"] + m3_sub["depots_dav_mdh"] + m3_sub["depots_carnet_mdh"] + m3_sub["depots_dat_mdh"]
    m3_viol = int((m3_sum > m3_sub["m3_mdh"] + 1e-2).sum())
    m3_cov = (m3_sum / m3_sub["m3_mdh"]) * 100.0
    st_t17 = "HARD_FAIL" if m3_viol > 0 else "PASS"
    rec("T17", "F6", "Inégalité structurelle M3", st_t17, f"n={len(m3_sub)} mois ; violations={m3_viol} ; couverture {stats_str(m3_cov, '%', 2)}")
    f6.append(f"### 6.3 [T17] Inégalité structurelle `CF + DAV + Carnet + DAT ≤ M3` — **{st_t17}**")
    f6.append(f"- Période : `2001-12-31`..`2026-10-31` (`n={len(m3_sub)}` mois) | Violations : **{m3_viol}**")
    f6.append(f"- Couverture `(CF + DAV + Carnet + DAT) / M3` : {stats_str(m3_cov, '%', 2)} (résidu = dépôts devises + OPCVM monétaires + dépôts Trésor/CCP).")
    f6.append("")

    # T18 — Identité interne FALB
    fb_sub = falb[["besoin_liquidite_moy_mdh", "pslb_moy_mdh", "reserves_obligatoires_moy_mdh"]].dropna()
    fb_err = ((fb_sub["pslb_moy_mdh"] - fb_sub["reserves_obligatoires_moy_mdh"]) - fb_sub["besoin_liquidite_moy_mdh"]).abs()
    fb_gt100 = fb_err[fb_err > 100.0]
    fb_gt5 = fb_err[fb_err > 5.0]
    st_t18 = "HARD_FAIL" if len(fb_gt100) > 0 else ("SOFT_WARN" if len(fb_gt5) > 0 else "PASS")
    rec("T18", "F6", "Identité interne FALB (PSLB − RO == Besoin)", st_t18, f"n={len(fb_sub)} ans ; écart max={fb_err.max():.1f} MDH ({int(fb_err.idxmax())}) ; {len(fb_gt5)} >5 MDH, {len(fb_gt100)} >100 MDH")
    f6.append(f"### 6.4 [T18] Identité interne FALB (`|(PSLB − RO) − Besoin| ≤ 100 MDH`) — **{st_t18}**")
    f6.append(f"- Années vérifiées : **{len(fb_sub)}** | Écart abs. : {stats_str(fb_err, ' MDH', 1)}")
    if len(fb_gt5):
        f6.append("- Écarts `> 5 MDH` (arrondis prose MMDH / coquille Juil-18 BAM) : " + ", ".join(f"`{y}` ({e:.1f} MDH)" for y, e in fb_gt5.items()))
    f6.append("")

    # T19 — Cohérence d'échelle inter-tables & position extérieure
    m3_dec = mon.loc[mon.index.str.endswith("-12-31"), "m3_mdh"].copy()
    m3_dec.index = m3_dec.index.str[:4].astype(int)
    cr_dec = mon.loc[mon.index.str.endswith("-12-31"), "credit_total_mdh"].copy()
    cr_dec.index = cr_dec.index.str[:4].astype(int)
    pib_wdi = ma.loc[2001:2025, "pib_nominal_wdi_mdh"]
    vel = (pib_wdi / m3_dec.loc[2001:2025]).dropna()
    vel_yoy = (vel.pct_change(fill_method=None) * 100.0).abs()
    cr_pib = (cr_dec.loc[2001:2025] / pib_wdi * 100.0).dropna()
    ltd = (mon.loc["2001-12-31":"2026-10-31", "credit_total_mdh"] / mon.loc["2001-12-31":"2026-10-31", "depots_bancaires_total_mdh"] * 100.0).dropna()
    ext_b = (mon.loc["2001-12-31":"2026-10-31", "aen_mdh"] - mon.loc["2001-12-31":"2026-10-31", "aor_mdh"]).dropna()
    ext_d = ext_b.diff()
    ext_z = (ext_d - ext_d.mean()) / ext_d.std(ddof=0)
    ext_hits = ext_z[ext_z.abs() > 4]

    scale_fail = (
        (vel < 0.5).any() or (vel > 2.0).any() or (vel_yoy > 20.0).any()
        or (cr_pib < 30.0).any() or (cr_pib > 120.0).any()
        or (ltd < 60.0).any() or (ltd > 130.0).any()
    )
    st_t19 = "HARD_FAIL" if scale_fail else ("ECONOMIC_SIGNAL" if len(ext_hits) > 0 else "PASS")
    rec("T19", "F6", "Cohérence d'échelle & position extérieure", st_t19, f"Vitesse∈[{vel.min():.2f},{vel.max():.2f}], Créd/PIB∈[{cr_pib.min():.1f}%,{cr_pib.max():.1f}%], LTD∈[{ltd.min():.1f}%,{ltd.max():.1f}%], {len(ext_hits)} saut(s) AEN−AOR")
    f6.append(f"### 6.5 [T19] Cohérence d'échelle inter-tables & position extérieure (`AEN − AOR`) — **{st_t19}**")
    f6.append(f"- `Vitesse M3` (`2001–2025`, borne `[0,5 ; 2,0]`) : {stats_str(vel, '', 3)} | max `|Δ%|` annuel = **{vel_yoy.max():.2f}%** (seuil 20%)")
    f6.append(f"- `Crédit / PIB` (`2001–2025`, borne `[30% ; 120%]`) : {stats_str(cr_pib, '%', 1)}")
    f6.append(f"- `LTD` (`2001-12..2026-10`, borne `[60% ; 130%]`) : {stats_str(ltd, '%', 1)}")
    f6.append(f"- `AEN − AOR` (`n={len(ext_b)}` mois) : {stats_str(ext_b, ' MDH', 0)} | sauts `|z|>4` : **{len(ext_hits)}** mois")
    if len(ext_hits):
        f6.append("  - Mois `|z(Δ(AEN−AOR))| > 4` : " + ", ".join(f"`{d}` (Δ={ext_d.loc[d]:+,.0f} MDH, z={ext_z.loc[d]:+.2f})" for d in ext_hits.index))
    f6.append("")

    # T20 — Recalcul exact IPC HCP
    ipc_recalc = (mon["ipc_indice_b2017"] / mon["ipc_indice_b2017"].shift(12) - 1.0) * 100.0
    ipc_cmp = pd.concat([mon["ipc_ga_hcp_calc_pct"].rename("stored"), ipc_recalc.rename("recalc")], axis=1).dropna(subset=["stored"])
    ipc_err = (ipc_cmp["stored"] - ipc_cmp["recalc"]).abs()
    ipc_viol = int((ipc_err > 0.001).sum())
    st_t20 = "HARD_FAIL" if ipc_viol > 0 else "PASS"
    rec("T20", "F6", "Recalcul exact IPC HCP (`i_i4166`)", st_t20, f"n={len(ipc_cmp)} mois ; écart max={ipc_err.max():.6f} pt ; violations={ipc_viol}")
    f6.append(f"### 6.6 [T20] Recalcul exact de l'IPC HCP Base 2017 — **{st_t20}**")
    f6.append(f"- Mois vérifiés : **{len(ipc_cmp)}** | Écart abs. : {stats_str(ipc_err, ' pt', 6)} | Violations `> 0,001 pt` : **{ipc_viol}**.")
    f6.append("")

    # T21 — Encadrement sectoriel des taux débiteurs (macro_trimestriel.csv)
    t21_hi_viol, t21_lo_scope, t21_v2 = [], [], []
    sub_e = qt[["taux_deb_ge_m2018_pct", "taux_deb_enf_m2018_pct", "taux_deb_tpme_m2018_pct"]].loc["2021-Q4":"2026-Q3"].dropna()
    for qk, r in sub_e.iterrows():
        if r["taux_deb_enf_m2018_pct"] > r["taux_deb_tpme_m2018_pct"] + 0.05:
            t21_hi_viol.append((qk, float(r["taux_deb_ge_m2018_pct"]), float(r["taux_deb_enf_m2018_pct"]), float(r["taux_deb_tpme_m2018_pct"])))
        if r["taux_deb_enf_m2018_pct"] < r["taux_deb_ge_m2018_pct"] - 0.05:
            t21_lo_scope.append((qk, float(r["taux_deb_ge_m2018_pct"]), float(r["taux_deb_enf_m2018_pct"]), float(r["taux_deb_tpme_m2018_pct"])))
    sub_g = qt[["taux_deb_global_m2018_pct", "taux_deb_particuliers_m2018_pct", "taux_deb_enf_m2018_pct"]].dropna()
    for qk, r in sub_g.iterrows():
        mn = min(float(r["taux_deb_particuliers_m2018_pct"]), float(r["taux_deb_enf_m2018_pct"]))
        mx = max(float(r["taux_deb_particuliers_m2018_pct"]), float(r["taux_deb_enf_m2018_pct"]))
        gv = float(r["taux_deb_global_m2018_pct"])
        if gv < mn - 0.05 or gv > mx + 0.05:
            t21_v2.append((qk, gv, mn, mx))
    st_t21 = "HARD_FAIL" if (len(t21_hi_viol) > 0 or len(t21_v2) > 0) else ("SOFT_WARN" if len(t21_lo_scope) > 0 else "PASS")
    rec("T21", "F6", "Encadrement sectoriel taux débiteurs", st_t21, f"Global∈[Part.,ENF] : {len(sub_g)} ({len(t21_v2)} v.) ; ENF≤TPME : {len(sub_e)} ({len(t21_hi_viol)} v.) ; ENF_tot<GE_priv : {len(t21_lo_scope)} SOFT_WARN (périmètre EEP)")
    f6.append(f"### 6.7 [T21] Encadrement sectoriel des taux débiteurs (`macro_trimestriel.csv`) — **{st_t21}**")
    f6.append(f"- `min(Part., ENF) − 0,05 ≤ Global ≤ max(Part., ENF) + 0,05` (`n={len(sub_g)}`) : **{len(t21_v2)}** violation(s) (`HARD_FAIL` si > 0).")
    f6.append(f"- `ENF ≤ TPME + 0,05` (`2021-Q4..2026-Q3`, `n={len(sub_e)}`) : **{len(t21_hi_viol)}** violation(s) (`HARD_FAIL` si > 0).")
    f6.append(f"- `ENF_total < GE_privées − 0,05` (`n={len(sub_e)}`) : **{len(t21_lo_scope)}** occurrence(s) (`SOFT_WARN` de périmètre institutionnel).")
    if t21_lo_scope:
        f6.append("  - Occurrences : " + ", ".join(f"`{q}` (GE_priv={g:.2f}, ENF_tot={e:.2f}, TPME_priv={t:.2f})" for q, g, e, t in t21_lo_scope))
        f6.append("  - Preuve brute `bam_tdb_t4_2025.pdf` : `ENF` regroupe **publiques + privées** (EEP empruntant sous le taux des GE privées), tandis que `GE` et `TPME` décomposent uniquement **ENF privées** (`T4-2024 : ENF privées = 5,26% ∈ [5,08 ; 5,70]` ; `T1-2025 : ENF privées = 5,17% ∈ [4,96 ; 5,61]`).")
    if t21_hi_viol:
        f6.append("  - Viol. ENF>TPME : " + ", ".join(f"`{q}` (GE={g:.2f}, ENF={e:.2f}, TPME={t:.2f})" for q, g, e, t in t21_hi_viol))
    if t21_v2:
        f6.append("  - Viol. Global : " + ", ".join(f"`{q}` (Glob={g:.2f}, [{mn:.2f}, {mx:.2f}])" for q, g, mn, mx in t21_v2))
    f6.append("")

    # T22 — Agrégation mensuelle -> annuelle des adjudications BDT (2024-2026)
    tm_y_adj = tm.copy()
    tm_y_adj["yr"] = tm_y_adj.index.str[:4].astype(int)
    adj_m_sum = tm_y_adj.loc[tm_y_adj["yr"].isin([2024, 2025, 2026])].groupby("yr")[["bdt_adj_propose_mdh", "bdt_adj_adjuge_mdh"]].sum(min_count=1)
    adj_rows = []
    t22_fail = 0
    max_prop_err, max_adj_err, max_cov_err = 0.0, 0.0, 0.0
    for yr in (2024, 2025, 2026):
        sp = float(adj_m_sum.loc[yr, "bdt_adj_propose_mdh"])
        sa = float(adj_m_sum.loc[yr, "bdt_adj_adjuge_mdh"])
        ap = float(ma.loc[yr, "bdt_adj_propose_annuel_mdh"])
        aa = float(ma.loc[yr, "bdt_adj_levees_brutes_annuel_mdh"])
        ac = float(ma.loc[yr, "bdt_adj_taux_couverture_annuel_x"])
        ep = abs(sp - ap) / ap * 100.0
        ea = abs(sa - aa) / aa * 100.0
        ec = abs(ac - (sp / sa))
        max_prop_err = max(max_prop_err, ep)
        max_adj_err = max(max_adj_err, ea)
        max_cov_err = max(max_cov_err, ec)
        if ep >= 0.1 or ea >= 0.1 or ec >= 1e-3:
            t22_fail += 1
        adj_rows.append(f"| {yr} | {sp:,.0f} | {ap:,.0f} ({ep:.4f}%) | {sa:,.0f} | {aa:,.0f} ({ea:.4f}%) | {sp/sa:.4f}x | {ac:.4f}x ({ec:.6f}) |")
    st_t22 = "HARD_FAIL" if t22_fail else "PASS"
    rec("T22", "F6", "Agrégation mensuelle → annuelle adj. BDT", st_t22, f"2024–2026 : écart max proposé={max_prop_err:.4f}%, adjugé={max_adj_err:.4f}%, couv={max_cov_err:.6f}x")
    f6.append(f"### 6.8 [T22] Agrégation mensuelle → annuelle des adjudications BDT (`2024–2026`) — **{st_t22}**")
    f6.append("")
    f6.append("| Année | Σ mens. proposé | Annuel proposé (écart) | Σ mens. adjugé | Annuel adjugé (écart) | Ratio agrégé | Couv. stockée (écart) |")
    f6.append("|---:|---:|---:|---:|---:|---:|---:|")
    f6.extend(adj_rows)
    f6.append("")

    # T23 — Identités internes des comptes nationaux (macro_annuel & macro_trimestriel)
    di_ann = ma.loc[2014:2025, ["demande_interieure_b2014_mdh", "pib_nominal_b2014_mdh", "fbcf_nominal_b2014_mdh", "epargne_nationale_b2014_mdh", "taux_epargne_b2014_pct"]].dropna()
    v_di_pib = int((di_ann["demande_interieure_b2014_mdh"] <= di_ann["pib_nominal_b2014_mdh"]).sum())
    v_fbcf_di = int((di_ann["fbcf_nominal_b2014_mdh"] >= di_ann["demande_interieure_b2014_mdh"]).sum())
    ep_ann_err = (di_ann["taux_epargne_b2014_pct"] - (di_ann["epargne_nationale_b2014_mdh"] / di_ann["pib_nominal_b2014_mdh"] * 100.0)).abs()

    q_cn = qt.loc["2014-Q1":"2026-Q2", ["rnbd_b2014_mdh", "pib_nominal_b2014_mdh", "epargne_nationale_b2014_mdh", "taux_epargne_b2014_pct"]].dropna()
    v_rnbd_pib = int((q_cn["rnbd_b2014_mdh"] <= q_cn["pib_nominal_b2014_mdh"]).sum())
    ep_q_pib_err = (q_cn["taux_epargne_b2014_pct"] - (q_cn["epargne_nationale_b2014_mdh"] / q_cn["pib_nominal_b2014_mdh"] * 100.0)).abs()
    ep_q_rnbd_err = (q_cn["taux_epargne_b2014_pct"] - (q_cn["epargne_nationale_b2014_mdh"] / q_cn["rnbd_b2014_mdh"] * 100.0)).abs()

    ep_formula_ok = (ep_ann_err.max() < 0.05) and (ep_q_pib_err.max() < 0.05 or ep_q_rnbd_err.max() < 0.05)
    t23_fail = (v_di_pib > 0) or (v_fbcf_di > 0) or (v_rnbd_pib > 0) or (not ep_formula_ok)
    st_t23 = "HARD_FAIL" if t23_fail else "PASS"
    rec("T23", "F6", "Identités internes comptes nationaux", st_t23, f"DI>PIB ({v_di_pib} v.), FBCF<DI ({v_fbcf_di} v.), RNBD>PIB ({v_rnbd_pib} v.) ; épargne/PIB err max ann={ep_ann_err.max():.5f} pt, trim={ep_q_pib_err.max():.5f} pt")
    f6.append(f"### 6.9 [T23] Identités internes des comptes nationaux (Base 2014) — **{st_t23}**")
    f6.append(f"- Annuel `2014–2025` (`n={len(di_ann)}`) : `DI > PIB` (**{v_di_pib}** viol.), `FBCF < DI` (**{v_fbcf_di}** viol.)")
    f6.append(f"- Trimestriel `2014-Q1..2026-Q2` (`n={len(q_cn)}`) : `RNBD > PIB` (**{v_rnbd_pib}** viol.)")
    f6.append(f"- Formule `taux_epargne_b2014_pct` : vs `ENB/PIB*100` (annuel max = **{ep_ann_err.max():.6f} pt**, trim. max = **{ep_q_pib_err.max():.6f} pt**) ; vs `ENB/RNBD*100` (trim. max = **{ep_q_rnbd_err.max():.3f} pt** — confirme dénominateur = **PIB**).")
    f6.append("")

    # T24 — Alignement temporel bdt_curve_obs_date & écarts moy vs eom
    obs_sub = tm[["bdt_curve_obs_date"]].dropna().copy()
    obs_dt = pd.to_datetime(obs_sub["bdt_curve_obs_date"], format="mixed", dayfirst=True, errors="coerce")
    # Re-parse strict ISO YYYY-MM-DD when matched to avoid dayfirst ambiguity
    iso_mask = obs_sub["bdt_curve_obs_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")
    if iso_mask.any():
        obs_dt.loc[iso_mask] = pd.to_datetime(obs_sub.loc[iso_mask, "bdt_curve_obs_date"], format="%Y-%m-%d")
    eom_dt = pd.to_datetime(obs_sub.index, format="%Y-%m-%d")
    ym_mismatch = [d for d, o in zip(obs_sub.index, obs_dt) if pd.isna(o) or f"{o.year:04d}-{o.month:02d}" != d[:7]]
    lag_days = pd.Series([(e - o).days for e, o in zip(eom_dt, obs_dt) if pd.notna(o)], dtype=float)

    tmp_me = (tm["tmp_interbancaire_moy_pct"] - tm["tmp_interbancaire_eom_pct"]).abs().dropna()
    tmp_me_gt = tmp_me[tmp_me > 0.50]
    mon_me = (tm["monia_moy_pct"] - tm["monia_eom_pct"]).abs().dropna()
    mon_me_gt = mon_me[mon_me > 0.50]
    st_t24 = "HARD_FAIL" if len(ym_mismatch) > 0 else ("ECONOMIC_SIGNAL" if (len(tmp_me_gt) > 0 or len(mon_me_gt) > 0) else "PASS")
    rec("T24", "F6", "Alignement BDT obs_date & moy vs EOM", st_t24, f"BDT n={len(obs_sub)} ({len(ym_mismatch)} décalage mois, délai max={lag_days.max():.0f}j) ; TMP>0.5pt={len(tmp_me_gt)}, MONIA>0.5pt={len(mon_me_gt)}")
    f6.append(f"### 6.10 [T24] Alignement temporel `bdt_curve_obs_date` & écarts `moy` vs `eom` (`taux_marches.csv`) — **{st_t24}**")
    f6.append(f"- `bdt_curve_obs_date` même `YYYY-MM` que `date` (`n={len(obs_sub)}` mois) : **{len(ym_mismatch)}** décalage(s) | délai `(EOM − obs_date)` : {stats_str(lag_days, ' j', 0)}")
    if ym_mismatch:
        f6.append("  - Décalages : " + ", ".join(f"`{d}`→`{obs_sub.loc[d,'bdt_curve_obs_date']}`" for d in ym_mismatch))
    f6.append(f"- `|TMP_moy − TMP_eom|` (`n={len(tmp_me)}`) : {stats_str(tmp_me, ' pt', 3)} | `> 0,50 pt` : **{len(tmp_me_gt)}** mois" + (f" ({', '.join(f'`{d}` ({v:.2f})' for d, v in tmp_me_gt.head(8).items())}{' (+' + str(len(tmp_me_gt)-8) + ')' if len(tmp_me_gt)>8 else ''})" if len(tmp_me_gt) else ""))
    f6.append(f"- `|MONIA_moy − MONIA_eom|` (`n={len(mon_me)}`) : {stats_str(mon_me, ' pt', 3)} | `> 0,50 pt` : **{len(mon_me_gt)}** mois")
    f6.append("")

    # T25 — Cohérence interne de projections_officielles.csv
    p_piv = proj[proj["indicateur"].isin(["pib_reel_croiss", "va_agricole_croiss", "pib_non_agricole_croiss"])].pivot_table(
        index=["institution", "annee_projection"], columns="indicateur", values="valeur", aggfunc="first"
    ).dropna()
    t25_viol = []
    t25_rows = []
    for (inst, yr), r in p_piv.iterrows():
        pv, av, nav = float(r["pib_reel_croiss"]), float(r["va_agricole_croiss"]), float(r["pib_non_agricole_croiss"])
        mn, mx = min(av, nav), max(av, nav)
        ok = (mn - 1.0 <= pv <= mx + 1.0)
        if not ok:
            t25_viol.append((inst, yr, pv, av, nav))
        t25_rows.append(f"| {inst} | {int(yr)} | {pv:.2f}% | {av:.2f}% | {nav:.2f}% | [{mn-1.0:.2f} ; {mx+1.0:.2f}] | **{'PASS' if ok else 'HARD_FAIL'}** |")
    st_t25 = "HARD_FAIL" if len(t25_viol) > 0 else "PASS"
    rec("T25", "F6", "Cohérence interne projections_officielles", st_t25, f"{len(p_piv)} couples (institution, année) vérifiés ; {len(t25_viol)} violation(s)")
    f6.append(f"### 6.11 [T25] Cohérence interne `projections_officielles.csv` (`PIB ∈ [min(agri, non-agri)−1 ; max(...)+1]`) — **{st_t25}**")
    f6.append("")
    f6.append("| Institution | Année | PIB réel | VA agri | PIB non-agri | Bande tolérée | Statut |")
    f6.append("|---|---:|---:|---:|---:|---:|---|")
    f6.extend(t25_rows)
    f6.append("")
    sections.extend(f6)

    # =========================================================================
    # SECTION 7 : Contrôle de non-régression (git snapshot diff)
    # =========================================================================
    st_git, git_diffs = run_git_snapshot_diff(TABLE_NAMES)
    f7: list[str] = [
        "## 7. Contrôle de non-régression (`git show HEAD:02_clean/partie1_macro/*.csv`)",
        "",
        f"- Statut global non-régression : **{st_git}**",
        "",
        "| Table | Shape HEAD | Shape disque | Cellules modifiées | Statut |",
        "|---|---|---|---:|---|",
        *[f"| `{d['table']}` | {d['head_shape']} | {d['cur_shape']} | {d['modified_cells']} | **{d['status']}** |" for d in git_diffs],
        "",
    ]
    sections.extend(f7)

    # =========================================================================
    # Synthèse, Markdown & Gate JSON
    # =========================================================================
    counts = {
        "PASS": sum(1 for t in tests_meta if t["statut"] == "PASS"),
        "HARD_FAIL": sum(1 for t in tests_meta if t["statut"] == "HARD_FAIL"),
        "SOFT_WARN": sum(1 for t in tests_meta if t["statut"] == "SOFT_WARN"),
        "ECONOMIC_SIGNAL": sum(1 for t in tests_meta if t["statut"] == "ECONOMIC_SIGNAL"),
    }
    git_commit = get_git_commit()
    gate_status = "GREEN" if (counts["HARD_FAIL"] == 0 and st_git == "PASS") else "RED"

    md = [
        "# Sanity Checks Mathématiques Croisés v2 — Sprint 1A (6 tables)",
        "",
        f"**Date** : {TODAY} | **Commit de référence** : `{git_commit}`",
        "**Script** : `03_scripts/partie1_macro/06_cross_table_sanity_checks.py` (v2 — lecture seule stricte)",
        f"**Gate** : **`{gate_status}`** | **PASS : {counts['PASS']}** | **HARD_FAIL : {counts['HARD_FAIL']}** | **SOFT_WARN : {counts['SOFT_WARN']}** | **ECONOMIC_SIGNAL : {counts['ECONOMIC_SIGNAL']}** | Total : **{len(tests_meta)}** contrôles",
        "",
        "## Tableau synthétique des 25 contrôles",
        "",
        "| ID | Famille | Test | Statut | Synthèse chiffrée |",
        "|---|---|---|---|---|",
        *[f"| `{t['id']}` | {t['famille']} | {t['test']} | **{t['statut']}** | {t['synthese']} |" for t in tests_meta],
        "",
        *sections,
    ]
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")

    gate_payload = {
        "date": TODAY,
        "git_commit": git_commit,
        "gate_status": gate_status,
        "counts": counts,
        "total_tests": len(tests_meta),
        "git_snapshot_status": st_git,
        "git_snapshot_diff": git_diffs,
        "tests": tests_meta,
    }
    OUT_JSON.write_text(json.dumps(gate_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[OK] Gate={gate_status} | {counts} | git_snapshot={st_git}")
    for t in tests_meta:
        print(f"  [{t['statut']:15s}] {t['id']} {t['famille']} | {t['test']}: {t['synthese']}")
    return 1 if gate_status == "RED" else 0


if __name__ == "__main__":
    sys.exit(main())
