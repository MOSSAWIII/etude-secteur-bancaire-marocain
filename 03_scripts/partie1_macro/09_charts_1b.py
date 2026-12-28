"""
09_charts_1b.py
Génération de 9 graphiques éditoriaux haute résolution (300 DPI) pour le Sprint 1B (Partie 1)
dans 04_outputs/partie1_macro/figures/.

RÈGLE ABSOLUE :
  - Lecture seule stricte sur 02_clean/partie1_macro/
  - Toutes les figures sont générées exclusivement depuis 02_clean/ et 04_outputs/partie1_macro/tables/
  - Respect des garde-fous Sprint 1A-FINAL (bdt_30a_pct et colonnes constantes à 0 exclues ;
    rupture 2018-Q1 signalée ; CF 2016 NA signalé).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
TAB_DIR = ROOT / "04_outputs" / "partie1_macro" / "tables"
FIG_DIR = ROOT / "04_outputs" / "partie1_macro" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Palette éditoriale sobre
NAVY = "#0B2D48"
TEAL = "#1F7A8C"
AMBER = "#D97706"
CRIMSON = "#B91C1C"
EMERALD = "#0F766E"
SLATE = "#64748B"
LIGHT = "#CBD5E1"
BG_BAND = "#EEF2F6"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.edgecolor": "#94A3B8",
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#E2E8F0",
    "grid.linewidth": 0.6,
    "grid.alpha": 0.9,
    "axes.axisbelow": True,
    "legend.frameon": True,
    "legend.facecolor": "white",
    "legend.edgecolor": "#E2E8F0",
    "legend.fontsize": 8.5,
    "figure.facecolor": "white",
})


def add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(0.015, 0.012, text, fontsize=7.6, color="#475569", ha="left", va="bottom", style="italic")


def save_fig(fig: plt.Figure, name: str) -> None:
    p = FIG_DIR / name
    fig.savefig(p, dpi=300, bbox_inches="tight", pad_inches=0.18, facecolor="white")
    plt.close(fig)
    print(f"[OK] {name} ({p.stat().st_size:,} B)")


def chart_g1(t11: pd.DataFrame) -> None:
    ann = t11[t11["frequence"] == "annuel"].copy()
    ann["yr"] = ann["periode"].astype(int)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.8), sharex=True, gridspec_kw={"height_ratios": [1.3, 1.0]})
    ax1.plot(ann["yr"], ann["credit_pib_pct"], color=NAVY, lw=2.3, marker="o", ms=4, label="Crédit bancaire / PIB (%)")
    ax1.plot(ann["yr"], ann["credit_pib_trend_hp"], color=AMBER, lw=1.8, ls="--", label="Tendance HP (λ=100)")
    ax1.set_ylabel("% du PIB")
    ax1.set_title("Cycle du crédit au Maroc : ratio Crédit/PIB et écart à la tendance (2001–2025)", loc="left", pad=10)
    ax1.legend(loc="upper left")
    # Annotate key points cleanly
    ax1.annotate(f"{ann.loc[ann['yr']==2001,'credit_pib_pct'].iloc[0]:.1f}%", (2001, ann.loc[ann['yr']==2001,'credit_pib_pct'].iloc[0]), textcoords="offset points", xytext=(-4, 9), fontsize=8, color=NAVY)
    ax1.annotate(f"{ann.loc[ann['yr']==2025,'credit_pib_pct'].iloc[0]:.1f}%", (2025, ann.loc[ann['yr']==2025,'credit_pib_pct'].iloc[0]), textcoords="offset points", xytext=(-24, -15), fontsize=8, color=NAVY, fontweight="bold")

    gap = ann["credit_pib_gap_hp_pt"]
    colors = [CRIMSON if v > 0 else TEAL for v in gap]
    ax2.bar(ann["yr"], gap, color=colors, width=0.68, alpha=0.88)
    ax2.axhline(0, color="#334155", lw=0.9)
    ax2.axhline(2.0, color=CRIMSON, lw=0.7, ls=":", alpha=0.6)
    ax2.axhline(-2.0, color=TEAL, lw=0.7, ls=":", alpha=0.6)
    ax2.set_ylabel("Credit-to-GDP gap\n(points de PIB)")
    ax2.set_xticks(range(2001, 2026, 2))
    ax2.set_xlim(2000.3, 2025.7)
    ax2.set_ylim(gap.min() - 1.5, gap.max() + 1.5)
    ax2.text(2001.0, gap.max() + 0.6, "Phase d'expansion (> 0) / Phase de refroidissement (< 0)", fontsize=8, color="#475569")

    fig.tight_layout(rect=[0, 0.035, 1, 1])
    add_footer(fig, "Sources : BAM (T12 crédit total fin déc.), Banque Mondiale WDI / HCP Base 2014 (PIB nominal). Filtre HP annuel λ=100.")
    save_fig(fig, "G1_credit_pib_gap.png")


def chart_g2(mon: pd.DataFrame) -> None:
    d = pd.to_datetime(mon.index)
    m = mon.copy()
    m["dt"] = d
    m = m.dropna(subset=["credit_total_mdh"])

    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10.5, 8.6), sharex=True, gridspec_kw={"height_ratios": [1.1, 1.1, 0.85]})
    # Panel 1: Parts par objet
    tot = m["credit_total_mdh"]
    objs = [
        ("Trésorerie", m["credit_tresorerie_mdh"] / tot * 100, NAVY),
        ("Immobilier", m["credit_immobilier_mdh"] / tot * 100, TEAL),
        ("Équipement", m["credit_equipement_mdh"] / tot * 100, AMBER),
        ("Consommation", m["credit_conso_mdh"] / tot * 100, EMERALD),
    ]
    ax1.stackplot(m["dt"], [o[1] for o in objs], labels=[o[0] for o in objs], colors=[o[2] for o in objs], alpha=0.88)
    ax1.set_ylabel("Part du crédit total (%)")
    ax1.set_ylim(0, 100)
    ax1.set_title("Structure du crédit bancaire (objet & agent) et qualité d'actifs — CES (2001–2026)", loc="left", pad=10)
    ax1.legend(loc="upper left", ncol=4)

    # Panel 2: Parts par agent
    agts = [
        ("SNF privées", m["credit_snf_privees_mdh"] / tot * 100, NAVY),
        ("Ménages", m["credit_menages_mdh"] / tot * 100, TEAL),
        ("SNF publiques", m["credit_snf_publiques_mdh"] / tot * 100, AMBER),
        ("Autres soc. fin.", m["credit_asf_mdh"] / tot * 100, SLATE),
    ]
    ax2.stackplot(m["dt"], [a[1] for a in agts], labels=[a[0] for a in agts], colors=[a[2] for a in agts], alpha=0.88)
    ax2.set_ylabel("Part du crédit total (%)")
    ax2.set_ylim(0, 100)
    ax2.legend(loc="upper left", ncol=4)

    # Panel 3: Taux CES
    ax3.plot(m["dt"], m["taux_ces_pct"], color=CRIMSON, lw=2.0, label="Taux de créances en souffrance (CES, %)")
    ax3.fill_between(m["dt"], m["taux_ces_pct"], color=CRIMSON, alpha=0.10)
    last_dt, last_v = m["dt"].iloc[-1], m["taux_ces_pct"].iloc[-1]
    ax3.annotate(f"{last_v:.2f}%", (last_dt, last_v), textcoords="offset points", xytext=(-38, 6), fontsize=8.2, color=CRIMSON, fontweight="bold")
    ax3.set_ylabel("Taux CES (%)")
    ax3.legend(loc="upper right")
    ax3.xaxis.set_major_locator(mdates.YearLocator(2))
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout(rect=[0, 0.03, 1, 1])
    add_footer(fig, "Sources : BAM Tableaux T12 (par objet & CES) et T13 (par secteur institutionnel), déc. 2001 – oct. 2026. Résidu = créances diverses / APU locales / ISBLSM.")
    save_fig(fig, "G2_credit_structure_ces.png")


def chart_g3(mon: pd.DataFrame) -> None:
    m = mon.copy()
    m["dt"] = pd.to_datetime(m.index)
    m = m.dropna(subset=["depots_bancaires_total_mdh"])
    dtot = m["depots_bancaires_total_mdh"]
    ltd = m["credit_total_mdh"] / dtot * 100.0

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.8), sharex=True, gridspec_kw={"height_ratios": [1.1, 1.0]})
    ax1.stackplot(
        m["dt"],
        m["depots_dav_mdh"] / dtot * 100.0,
        m["depots_carnet_mdh"] / dtot * 100.0,
        m["depots_dat_mdh"] / dtot * 100.0,
        labels=["DAV (à vue)", "Comptes sur carnet", "DAT & bons de caisse"],
        colors=[NAVY, TEAL, AMBER],
        alpha=0.88,
    )
    ax1.set_ylabel("Part des dépôts (%)")
    ax1.set_ylim(0, 102)
    ax1.set_title("Structure des dépôts, ratio Crédits/Dépôts (LTD) et concurrence OPCVM (2001–2026)", loc="left", pad=10)
    ax1.legend(loc="lower left", ncol=3)

    # Panel 2: LTD left axis, OPCVM encours MMDH right axis
    l1, = ax2.plot(m["dt"], ltd, color=NAVY, lw=2.0, label="Ratio LTD (Crédits / Dépôts, %, axe gauche)")
    ax2.axhline(100, color=SLATE, lw=0.8, ls=":")
    ax2.set_ylabel("Ratio LTD (%)", color=NAVY)
    ax2.tick_params(axis="y", labelcolor=NAVY)

    ax2r = ax2.twinx()
    ax2r.spines["top"].set_visible(False)
    l2, = ax2r.plot(m["dt"], m["opcvm_monetaires_encours_mdh"] / 1000.0, color=EMERALD, lw=1.6, ls="--", label="OPCVM monétaires (MMDH, axe droit)")
    l3, = ax2r.plot(m["dt"], m["opcvm_obligations_encours_mdh"] / 1000.0, color=CRIMSON, lw=1.8, label="OPCVM obligations (MMDH, axe droit)")
    ax2r.set_ylabel("Encours OPCVM (MMDH)", color=CRIMSON)
    ax2r.tick_params(axis="y", labelcolor=CRIMSON)
    ax2.legend([l1, l2, l3], [l1.get_label(), l2.get_label(), l3.get_label()], loc="upper left", fontsize=8)
    ax2.xaxis.set_major_locator(mdates.YearLocator(2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout(rect=[0, 0.035, 1, 1])
    add_footer(fig, "Sources : BAM Tableaux T05 (OPCVM monétaires, dès janv. 2005), T06 (dépôts), T12 (crédit), T26 (OPCVM obligations, dès déc. 2011). Fin oct. 2026.")
    save_fig(fig, "G3_depots_ltd_opcvm.png")


def chart_g4(ma: pd.DataFrame, mon: pd.DataFrame) -> None:
    m = mon.copy()
    m["dt"] = pd.to_datetime(m.index)
    m = m.dropna(subset=["banques_total_actif_mdh", "m3_mdh"])
    bdt_act = m["banques_titres_ac_bdt_mdh"] / m["banques_total_actif_mdh"] * 100.0
    cnac_m3 = m["cnac_mdh"] / m["m3_mdh"] * 100.0

    sub_ma = ma.loc[2014:2025].copy()
    yrs = sub_ma.index.to_numpy()
    gap_si = sub_ma["taux_epargne_b2014_pct"] - sub_ma["taux_investissement_fbc_b2014_pct"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.8), gridspec_kw={"height_ratios": [1.0, 1.05]})
    ax1.plot(yrs, sub_ma["taux_epargne_b2014_pct"], color=TEAL, lw=2.1, marker="o", ms=4.5, label="Taux d'épargne nationale (% PIB)")
    ax1.plot(yrs, sub_ma["taux_investissement_fbc_b2014_pct"], color=AMBER, lw=2.1, marker="s", ms=4.5, label="Taux d'investissement brut FBC (% PIB)")
    ax1.fill_between(yrs, sub_ma["taux_epargne_b2014_pct"], sub_ma["taux_investissement_fbc_b2014_pct"], color=CRIMSON, alpha=0.10, label="Besoin de financement net")
    ax1.set_title("Épargne vs investissement (2014–2025) et poids souverain dans les bilans bancaires (2001–2026)", loc="left", pad=10)
    ax1.set_ylabel("% du PIB")
    ax1.set_xticks(yrs)
    ax1.set_ylim(24.0, 34.5)
    ax1.legend(loc="upper left", ncol=3, fontsize=8)
    ax1.annotate(f"{gap_si.loc[2014]:+.1f} pt", (2014, sub_ma.loc[2014, "taux_epargne_b2014_pct"]), textcoords="offset points", xytext=(8, 30), ha="center", fontsize=7.6, color=CRIMSON, fontweight="bold")
    ax1.annotate(f"{gap_si.loc[2020]:+.1f} pt", (2020, sub_ma.loc[2020, "taux_epargne_b2014_pct"]), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=7.6, color=CRIMSON)
    ax1.annotate(f"{gap_si.loc[2025]:+.1f} pt", (2025, sub_ma.loc[2025, "taux_epargne_b2014_pct"]), textcoords="offset points", xytext=(-2, -14), ha="center", fontsize=7.6, color=CRIMSON)

    ax2.plot(m["dt"], bdt_act, color=NAVY, lw=2.0, label="Portefeuille BDT banques / Total actif (%)")
    ax2.plot(m["dt"], cnac_m3, color=CRIMSON, lw=1.8, ls="--", label="CNAC / M3 (%)")
    ax2.set_ylabel("%")
    ax2.legend(loc="upper left", ncol=2)
    ax2.xaxis.set_major_locator(mdates.YearLocator(2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout(rect=[0, 0.035, 1, 1])
    add_footer(fig, "Sources : HCP Base 2014 (épargne & FBC, 2014–2025) ; BAM Tableaux T03, T06, T08, T10 (BDT banques, CNAC, M3, déc. 2001 – oct. 2026).")
    save_fig(fig, "G4_epargne_fbcf_eviction.png")


def chart_g5(falb: pd.DataFrame) -> None:
    yrs = falb.index.to_numpy()
    cf = falb["effet_circulation_fiduciaire_mdh"].fillna(0.0) / 1000.0
    aor = falb["effet_aor_mdh"] / 1000.0
    tres = falb["effet_tresor_mdh"] / 1000.0
    aut = falb["effet_autres_facteurs_mdh"] / 1000.0
    besoin = falb["besoin_liquidite_moy_mdh"] / 1000.0
    interv = falb["interventions_bam_moy_mdh"] / 1000.0

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.0, 7.2), sharex=True, gridspec_kw={"height_ratios": [1.25, 1.0]})
    w = 0.21
    ax1.bar(yrs - 1.5 * w, cf, width=w, color=CRIMSON, label="Effet CF (NA en 2016*)")
    ax1.bar(yrs - 0.5 * w, aor, width=w, color=TEAL, label="Effet AOR")
    ax1.bar(yrs + 0.5 * w, tres, width=w, color=AMBER, label="Effet Trésor (PNT unifié)")
    ax1.bar(yrs + 1.5 * w, aut, width=w, color=SLATE, alpha=0.8, label="Autres facteurs")
    ax1.axhline(0, color="#334155", lw=0.8)
    ax1.set_ylabel("Impact liquidité (MMDH)\n(>0 expansif, <0 restrictif)")
    ax1.set_title("Facteurs Autonomes de Liquidité (FALB), besoin bancaire et interventions BAM (2007–2025)", loc="left", pad=10)
    ax1.legend(loc="upper left", ncol=4, fontsize=8)
    ax1.annotate("CF 2016 :\nNA*", (2016, 33), ha="center", va="bottom", fontsize=7.5, color=CRIMSON, fontweight="bold")

    ax2.bar(yrs, -besoin, color=NAVY, alpha=0.35, width=0.62, label="Besoin moyen de liquidité (−Besoin, MMDH)")
    ax2.plot(yrs, interv, color=CRIMSON, lw=2.2, marker="o", ms=4.5, label="Interventions totales moyennes BAM (MMDH)")
    ax2.set_ylabel("MMDH")
    ax2.set_xticks(yrs)
    ax2.set_xticklabels([str(y) for y in yrs], rotation=0, fontsize=8.5)
    ax2.legend(loc="upper left", ncol=2, fontsize=8.5)
    ax2.annotate(f"{interv.loc[2025]:.1f}", (2025, interv.loc[2025]), textcoords="offset points", xytext=(-4, 7), ha="center", fontsize=8, color=CRIMSON, fontweight="bold")

    fig.tight_layout(rect=[0, 0.04, 1, 1])
    add_footer(fig, "Sources : Bank Al-Maghrib, Rapports annuels 2007–2025 (Tableaux XI-1 / A9.3 / A8.3 / A7.3 & prose). *Coquille PDF BAM RA 2016 p.272 : CF annuel officiel laissé NA.")
    save_fig(fig, "G5_falb_liquidite_bam.png")


def chart_g6(tm: pd.DataFrame, m_comp: pd.DataFrame) -> None:
    d = pd.to_datetime(tm.index)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.8), sharex=True, gridspec_kw={"height_ratios": [1.1, 1.0]})
    ax1.step(d, tm["taux_directeur_long_pct"], where="post", color=NAVY, lw=2.2, label="Taux directeur BAM (%)")
    ax1.plot(d, tm["tmp_interbancaire_moy_pct"], color=AMBER, lw=1.3, alpha=0.9, label="TMP interbancaire moy. (%)")
    ax1.plot(d, tm["monia_moy_pct"], color=EMERALD, lw=1.6, label="MONIA moy. (dès janv. 2020, %)")
    ax1.set_ylabel("%")
    ax1.set_title("Corridor monétaire (TD, TMP, MONIA) et taux directeur réel ex-post (2000–2026)", loc="left", pad=10)
    ax1.legend(loc="upper right", ncol=3, fontsize=8.2)
    ax1.axvspan(pd.Timestamp("2001-01-01"), pd.Timestamp("2007-06-30"), color=BG_BAND, alpha=0.9, zorder=0)
    ax1.text(pd.Timestamp("2004-03-01"), 5.15, "Surliquidité\n(TMP < TD)", fontsize=7.6, color="#475569", ha="center")

    td_r = m_comp["td_reel_pct"]
    ax2.plot(d, td_r, color=CRIMSON, lw=1.7, label="Taux directeur réel ex-post (TD − IPC composite, %)")
    ax2.axhline(0, color="#334155", lw=0.9)
    ax2.fill_between(d, td_r, 0, where=(td_r < 0), interpolate=True, color=CRIMSON, alpha=0.14)
    ax2.fill_between(d, td_r, 0, where=(td_r >= 0), interpolate=True, color=TEAL, alpha=0.14)
    ax2.set_ylabel("Taux réel (%)")
    ax2.legend(loc="lower left", fontsize=8.2)
    ax2.xaxis.set_major_locator(mdates.YearLocator(2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout(rect=[0, 0.035, 1, 1])
    add_footer(fig, "Sources : BAM (RA 2000, TMP, MONIA, TD dès 2006-12), BRI (2001–2006-11), IPC composite (FMI IFS 2000–2017, HCP Base 2017 2018–2026-08, BAM 2026-09..11).")
    save_fig(fig, "G6_corridor_taux_reel.png")


def chart_g7(tm: pd.DataFrame) -> None:
    sub = tm.loc["2004-02-29":"2026-12-31"].copy()
    d = pd.to_datetime(sub.index)
    slope = (sub["bdt_10a_pct"] - sub["bdt_52s_pct"]) * 100.0

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.8), sharex=True, gridspec_kw={"height_ratios": [1.2, 0.95]})
    ax1.plot(d, sub["bdt_52s_pct"], color=SLATE, lw=1.4, label="BDT 52s")
    ax1.plot(d, sub["bdt_2a_pct"], color=TEAL, lw=1.5, label="BDT 2A")
    ax1.plot(d, sub["bdt_5a_pct"], color=AMBER, lw=1.6, label="BDT 5A")
    ax1.plot(d, sub["bdt_10a_pct"], color=NAVY, lw=2.1, label="BDT 10A")
    ax1.set_ylabel("Rendement (%)")
    ax1.set_title("Courbe secondaire des Bons du Trésor (BDT) et pente 10A − 52s (2004–2026)", loc="left", pad=10)
    ax1.legend(loc="upper right", ncol=4, fontsize=8.3)

    ax2.plot(d, slope, color=NAVY, lw=1.6, label="Pente 10A − 52s (pb)")
    ax2.axhline(0, color="#334155", lw=0.8)
    ax2.fill_between(d, slope, 0, where=(slope >= 0), interpolate=True, color=TEAL, alpha=0.18)
    ax2.fill_between(d, slope, 0, where=(slope < 0), interpolate=True, color=CRIMSON, alpha=0.22)
    last_d, last_s = d[-1], slope.iloc[-1]
    ax2.annotate(f"{last_s:.0f} pb", (last_d, last_s), textcoords="offset points", xytext=(-30, 6), fontsize=8, color=NAVY, fontweight="bold")
    ax2.set_ylabel("Points de base (pb)")
    ax2.set_ylim(0, 265)
    ax2.legend(loc="upper right")
    ax2.xaxis.set_major_locator(mdates.YearLocator(2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout(rect=[0, 0.035, 1, 1])
    add_footer(fig, "Source : BAM, courbe secondaire des BDT fin de mois (interpolation linéaire entre maturités résiduelles, sans extrapolation). BDT 30A exclue (20 obs.).")
    save_fig(fig, "G7_courbe_bdt_pente.png")


def chart_g8(qt: pd.DataFrame, tm: pd.DataFrame) -> None:
    sub_q = qt.loc["2010-Q1":"2026-Q3"].copy()
    dq = pd.to_datetime(sub_q["date_fin_trimestre"])
    tm_sub = tm.loc["2010-01-31":"2026-11-30"].copy()
    dm = pd.to_datetime(tm_sub.index)

    fig, ax = plt.subplots(figsize=(11.0, 5.8))
    ax.step(dm, tm_sub["taux_directeur_long_pct"], where="post", color=NAVY, lw=2.0, label="Taux directeur BAM")
    ax.plot(dm, tm_sub["taux_dat_12m_pct"], color=SLATE, lw=1.6, ls="--", label="DAT 12 mois (dès sept. 2013)")

    # Régime pre2018 vs m2018 STRICTEMENT non reliés
    pre_m = sub_q["date_fin_trimestre"] <= "2017-12-31"
    post_m = sub_q["date_fin_trimestre"] >= "2018-04-01"
    ax.plot(dq[pre_m], sub_q.loc[pre_m, "taux_deb_global_pre2018_pct"], color=CRIMSON, lw=2.0, label="Taux débiteur global (pré-2018)")
    ax.plot(dq[post_m], sub_q.loc[post_m, "taux_deb_global_m2018_pct"], color=CRIMSON, lw=2.2, label="Taux débiteur global (m2018)")
    ax.plot(dq[post_m], sub_q.loc[post_m, "taux_deb_conso_m2018_pct"], color=AMBER, lw=1.5, ls="-.", label="Crédit conso (m2018)")
    ax.plot(dq[post_m], sub_q.loc[post_m, "taux_deb_tpme_m2018_pct"], color=TEAL, lw=1.5, label="TPME privées (m2018, dès T4-2021)")
    ax.plot(dq[post_m], sub_q.loc[post_m, "taux_deb_ge_m2018_pct"], color=EMERALD, lw=1.5, label="GE privées (m2018, dès T4-2021)")

    # Ligne verticale de rupture méthodologique 2018-Q1
    brk = pd.Timestamp("2018-03-31")
    ax.axvline(brk, color="#0F172A", lw=1.3, ls="--", alpha=0.8)
    ax.text(brk + pd.Timedelta(days=45), 7.45, "Rupture méthodologique\nenquête BAM (2018-Q1)", fontsize=8, color="#0F172A", va="top")

    ax.set_ylabel("%")
    ax.set_title("Transmission monétaire : TD → DAT 12M → taux débiteurs par segment (2010–2026)", loc="left", pad=10)
    ax.set_ylim(1.2, 7.8)
    ax.legend(loc="lower left", ncol=2, fontsize=8)
    ax.xaxis.set_major_locator(mdates.YearLocator(2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    fig.tight_layout(rect=[0, 0.04, 1, 1])
    add_footer(fig, "Sources : BAM (TD, DAT 12M, enquête taux débiteurs pré-2018 & PDF réforme 2018 T2-2018..T3-2026). Note T21 : la ligne ENF (non tracée) inclut les EEP publiques ; GE & TPME = ENF privées.")
    save_fig(fig, "G8_passthrough_taux_debiteurs.png")


def chart_g9(t13: pd.DataFrame) -> None:
    sc = t13[t13["bloc"] == "scenarios_2026_2028"].copy()
    sc["annee"] = sc["annee"].astype(int)

    panels = [
        ("pib_non_agricole_croiss_pct", "Croissance PIB non agricole (%)"),
        ("inflation_ipc_pct", "Inflation IPC moyenne (%)"),
        ("taux_directeur_eop_pct", "Taux directeur fin de période (%)"),
        ("besoin_liquidite_moy_bam_mmdh", "Besoin moyen liquidité BAM (MMDH)"),
        ("credit_bancaire_croiss_pct", "Croissance crédit bancaire (%)"),
        ("taux_ces_pct", "Taux de CES (%)"),
    ]
    colors = {"Central": NAVY, "Haussier": EMERALD, "Baissier": CRIMSON}
    styles = {"Central": "-", "Haussier": "--", "Baissier": "-."}

    fig, axes = plt.subplots(2, 3, figsize=(12.2, 7.2), sharex=True)
    for ax, (var, title) in zip(axes.flat, panels):
        sub = sc[sc["variable"] == var]
        for s_name in ("Central", "Haussier", "Baissier"):
            d_s = sub[sub["scenario"] == s_name].sort_values("annee")
            ax.plot(d_s["annee"], d_s["valeur"], color=colors[s_name], ls=styles[s_name], lw=2.0, marker="o", ms=5, label=s_name)
        # Overlay official reference markers (from Central rows)
        ref = sub[sub["scenario"] == "Central"].sort_values("annee")
        if ref["ref_bam"].notna().any():
            r_b = ref.dropna(subset=["ref_bam"])
            ax.scatter(r_b["annee"], r_b["ref_bam"], marker="D", s=45, facecolors="none", edgecolors=AMBER, linewidths=1.5, zorder=5, label="BAM RPM T4-26")
        if ref["ref_hcp"].notna().any():
            r_h = ref.dropna(subset=["ref_hcp"])
            ax.scatter(r_h["annee"] - 0.06, r_h["ref_hcp"], marker="^", s=48, color="#2563EB", zorder=5, label="HCP BEE 2027")
        if ref["ref_mef"].notna().any():
            r_m = ref.dropna(subset=["ref_mef"])
            ax.scatter(r_m["annee"] + 0.06, r_m["ref_mef"], marker="s", s=38, color="#7C3AED", zorder=5, label="MEF PLF 2027")
        ax.set_title(title, fontsize=10, loc="left")
        ax.set_xticks([2026, 2027, 2028])
        ax.set_xlim(2025.7, 2028.3)

    # Single unified legend
    handles, labels = [], []
    for ax in axes.flat:
        h, l = ax.get_legend_handles_labels()
        for hi, li in zip(h, l):
            if li not in labels:
                handles.append(hi)
                labels.append(li)
    fig.legend(handles, labels, loc="upper center", ncol=6, bbox_to_anchor=(0.5, 0.94), fontsize=8.8)
    fig.suptitle("Scénarios prospectifs 2026–2028 : trajectoires Central / Haussier / Baissier vs références officielles", fontsize=13, fontweight="bold", y=0.985)
    fig.tight_layout(rect=[0, 0.035, 1, 0.90])
    add_footer(fig, "Sources : Ancrage Central sur BAM RPM T4 2026, HCP BEE 2027, MEF PLF 2027 et derniers réalisés (CES oct. 2026 = 8,02%, besoin oct-nov 2026 = −136,2 MMDH).")
    save_fig(fig, "G9_scenarios_2026_2028.png")


def main() -> None:
    ma = pd.read_csv(CLEAN_DIR / "macro_annuel.csv", na_values=["NA"]).set_index("annee")
    qt = pd.read_csv(CLEAN_DIR / "macro_trimestriel.csv", na_values=["NA"]).set_index("trimestre")
    mon = pd.read_csv(CLEAN_DIR / "monetaire_mensuel.csv", na_values=["NA"]).set_index("date")
    tm = pd.read_csv(CLEAN_DIR / "taux_marches.csv", na_values=["NA"]).set_index("date")
    falb = pd.read_csv(CLEAN_DIR / "falb_annuel.csv", na_values=["NA"]).set_index("annee")

    m_comp = pd.read_csv(TAB_DIR / "series_composites_mensuel_1b.csv", na_values=["NA"]).set_index("date")
    t11 = pd.read_csv(TAB_DIR / "tab_11_cycles_credit_epargne.csv", na_values=["NA"])
    t13 = pd.read_csv(TAB_DIR / "tab_13_synthese_cyclique_scenarios.csv", na_values=["NA"])

    chart_g1(t11)
    chart_g2(mon)
    chart_g3(mon)
    chart_g4(ma, mon)
    chart_g5(falb)
    chart_g6(tm, m_comp)
    chart_g7(tm)
    chart_g8(qt, tm)
    chart_g9(t13)
    print("All 9 Sprint 1B charts generated cleanly at 300 DPI.")


if __name__ == "__main__":
    main()
