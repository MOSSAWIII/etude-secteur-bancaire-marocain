"""
16_charts_1d.py
Sprint 1D-2 — Génération des 5 graphiques haute résolution (300 DPI)
dans 04_outputs/partie1_macro/figures/ :
  - G14_ces_ventilation_couverture.png
  - G15_credit_secteurs_participatif.png
  - G16_detenteurs_bdt_structure.png
  - G17_aor_moteurs_canal_climatique.png
  - G18_benchmark_international_chantiers.png

RÈGLE ABSOLUE :
  - Lecture seule sur 02_clean/ et sur tous les livrables 1A–1C.
  - Toutes les figures sont tracées depuis 02_clean/partie1_enrichissement/ et
    04_outputs/partie1_macro/tables/tab_19..tab_23.
  - Style éditorial sobre cohérent avec G1–G13 (DejaVu Sans, 300 DPI).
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
DIR_1D = ROOT / "02_clean" / "partie1_enrichissement"
TAB_DIR = ROOT / "04_outputs" / "partie1_macro" / "tables"
FIG_DIR = ROOT / "04_outputs" / "partie1_macro" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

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
    "font.size": 9.3,
    "axes.titlesize": 11.0,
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
    "legend.fontsize": 8.0,
    "figure.facecolor": "white",
})


def add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(0.015, 0.008, text, fontsize=7.4, color="#475569", ha="left", va="bottom", style="italic")


def save_fig(fig: plt.Figure, name: str) -> None:
    p = FIG_DIR / name
    fig.savefig(p, dpi=300, bbox_inches="tight", pad_inches=0.20, facecolor="white")
    plt.close(fig)
    print(f"[OK] {name} ({p.stat().st_size:,} B)")


# ======================================================================
# G14 — CES ventilation & coussin de provisions (risque net)
# ======================================================================
def chart_g14() -> None:
    t19 = pd.read_csv(TAB_DIR / "tab_19_ces_risque_net_1d.csv")

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.6, 5.4), gridspec_kw={"width_ratios": [1.05, 1.15], "wspace": 0.28}
    )

    # Panneau A : Taux de CES par segment
    yrs = t19["annee"]
    ax1.plot(yrs, t19["taux_ces_entreprises_pct"], "-o", color=CRIMSON, lw=2.1, ms=4.5, label="Entreprises non fin. (EC)")
    ax1.plot(yrs, t19["taux_ces_menages_pct"], "-s", color=AMBER, lw=2.0, ms=4.3, label="Ménages (EC)")
    ax1.plot(yrs, t19["taux_ces_global_pct"], "-^", color=NAVY, lw=2.2, ms=4.8, label="Global (Banques)")

    r25 = t19[t19["annee"] == 2025].iloc[0]
    ax1.text(2025.18, r25["taux_ces_entreprises_pct"], f"{r25['taux_ces_entreprises_pct']:.1f} %", color=CRIMSON, fontsize=8.0, fontweight="bold", va="center")
    ax1.text(2025.18, r25["taux_ces_menages_pct"], f"{r25['taux_ces_menages_pct']:.1f} %", color="#B45309", fontsize=8.0, fontweight="bold", va="center")
    ax1.text(2025.18, r25["taux_ces_global_pct"], f"{r25['taux_ces_global_pct']:.1f} %", color=NAVY, fontsize=8.0, fontweight="bold", va="center")
    ax1.axvspan(2019.6, 2020.4, color=BG_BAND, zorder=0)
    ax1.text(2020.0, 12.15, "Covid", ha="center", va="top", fontsize=7.2, color=SLATE)
    ax1.set_xlim(2013.6, 2026.5)
    ax1.set_ylim(6.3, 12.5)
    ax1.set_xticks(range(2014, 2026, 2))
    ax1.set_ylabel("Taux des créances en souffrance (%)")
    ax1.set_title("A. Taux de sinistralité par segment (base sociale)", loc="left", pad=9, fontsize=10.4)
    ax1.legend(loc="lower right", fontsize=7.9)

    # Panneau B : Provisions + Risque net non provisionné + taux de couverture
    sub = t19.dropna(subset=["provisions_ces_mdh", "risque_net_non_provisionne_mdh"]).copy()
    sy = sub["annee"]
    prov = sub["provisions_ces_mdh"] / 1000.0
    rnet = sub["risque_net_non_provisionne_mdh"] / 1000.0
    ax2.bar(sy, prov, width=0.64, color=TEAL, alpha=0.88, label="Provisions constituées (MMDH)")
    ax2.bar(sy, rnet, width=0.64, bottom=prov, color=CRIMSON, alpha=0.78, label="Risque net non provisionné (MMDH)")
    for y, p, rn in zip(sy, prov, rnet):
        if y in (2018, 2020, 2022, 2024, 2025):
            ax2.text(y, p * 0.40, f"{p:.1f}", ha="center", va="center", color="white", fontsize=7.0, fontweight="bold")
            if y == 2018:
                ax2.text(y, p + rn * 0.49, f"net\n{rn:.1f}", ha="center", va="center", color="white", fontsize=6.4, fontweight="bold", linespacing=0.95)
            elif y == 2022:
                ax2.text(y, p + rn + 4.8, f"net {rn:.1f}", ha="center", va="bottom", color=CRIMSON, fontsize=6.7, fontweight="bold")
            else:
                ax2.text(y, p + rn + 2.4, f"net {rn:.1f}", ha="center", va="bottom", color=CRIMSON, fontsize=6.7, fontweight="bold")

    ax2.set_ylim(0, 134)
    ax2.set_ylabel("Encours CES (MMDH, base sociale Banques)")
    ax2.set_xticks(sy)
    ax2.set_title("B. Coussin de provisions et risque net (2018–2025)", loc="left", pad=9, fontsize=10.4)

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.spines["right"].set_color(NAVY)
    ax2b.plot(sy, sub["taux_couverture_provisions_global_pct"], "-o", color=NAVY, lw=2.0, ms=4.5, label="Couverture globale (%)")
    ax2b.plot(sy, sub["taux_couverture_entreprises_pct"], "--^", color="#7C2D12", lw=1.4, ms=3.8, label="Couverture ENF (%)")
    ax2b.plot(sy, sub["taux_couverture_menages_pct"], ":s", color=AMBER, lw=1.6, ms=3.8, label="Couverture Ménages (%)")
    ax2b.set_ylim(54, 83)
    ax2b.set_ylabel("Taux de couverture par provisions (%)", color=NAVY)
    ax2b.tick_params(axis="y", labelcolor=NAVY)
    ax2b.grid(False)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.0, ncol=2)

    fig.suptitle(
        "Créances en souffrance (CES) : sinistralité asymétrique ENF / ménages et risque net de 32,9 MMDH en 2025",
        fontsize=12.4, fontweight="bold", x=0.015, ha="left", y=1.03,
    )
    fig.subplots_adjust(bottom=0.17, top=0.86)
    add_footer(
        fig,
        "Sources : Bank Al-Maghrib, Rapports annuels sur la supervision bancaire (DSB 2020–2025, base sociale). "
        "ENF et Ménages : périmètre Établissements de crédit (banques + sociétés de financement) ; Global et encours : Banques."
    )
    save_fig(fig, "G14_ces_ventilation_couverture.png")


# ======================================================================
# G15 — Crédit par branche productive (2026-Q3) & Finance participative
# ======================================================================
def chart_g15() -> None:
    t20 = pd.read_csv(TAB_DIR / "tab_20_secteurs_participatif_1d.csv")
    t3 = pd.read_csv(DIR_1D / "03_finance_participative.csv")
    t3["dt"] = pd.to_datetime(t3["date"])
    t3["dep_tot_mmdh"] = (t3["depots_a_vue_participatifs_mdh"] + t3["depots_investissement_mdh"]) / 1000.0

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(14.0, 5.5), gridspec_kw={"width_ratios": [1.08, 1.12], "wspace": 0.30}
    )

    # Panneau A : 7 branches productives (hors Services/Autres)
    br = t20[(t20["bloc"] == "branches_2026Q3") & (~t20["label"].isin(["Total", "Services/Autres"]))].copy()
    br = br.sort_values("encours_mdh", ascending=True).reset_index(drop=True)
    y = np.arange(len(br))
    colors = [CRIMSON if g < 0 else (EMERALD if g >= 11 else TEAL) for g in br["croiss_ga_pct"]]
    ax1.barh(y, br["encours_mdh"] / 1000.0, height=0.62, color=colors, alpha=0.88)
    for i, r in br.iterrows():
        v = r["encours_mdh"] / 1000.0
        ga = r["croiss_ga_pct"]
        c_txt = CRIMSON if ga < 0 else (EMERALD if ga >= 11 else NAVY)
        ax1.text(v + 2.2, i, f"{v:.1f} MMDH  ({ga:+.1f} % GA)", va="center", ha="left", fontsize=7.6, color=c_txt, fontweight="bold")
    ax1.set_yticks(y)
    ax1.set_yticklabels(br["label"], fontsize=8.4)
    ax1.set_xlim(0, 204)
    ax1.set_xlabel("Encours à fin sept. 2026 (MMDH)")
    ax1.set_title("A. Branches productives (BAM T15, 2026-Q3)", loc="left", pad=9, fontsize=10.3)

    # Encadré explicite Services/Autres (zone libre en bas à droite, zéro collision avec Hôtels & Restaurants)
    sa = t20[t20["label"] == "Services/Autres"].iloc[0]
    ax1.text(
        0.99, 0.03,
        f"Note : « Services/Autres » (exclu)\n"
        f"= {sa['encours_mdh']/1000:.1f} MMDH ({sa['part_total_pct']:.1f} % total,\n"
        f"{sa['croiss_ga_pct']:+.1f} % GA) : ménages,\n"
        f"ASF et coll. locales.",
        transform=ax1.transAxes, ha="right", va="bottom", fontsize=6.8, color="#334155",
        bbox={"boxstyle": "round,pad=0.32", "fc": "#F8FAFC", "ec": LIGHT, "lw": 0.9},
    )

    # Panneau B : Finance participative (2018-10 à 2026-10)
    ax2.plot(t3["dt"], t3["financements_participatifs_total_mdh"] / 1000.0, color=NAVY, lw=2.3, label="Financements totaux (MMDH)")
    ax2.plot(t3["dt"], t3["mourabaha_immobiliere_mdh"] / 1000.0, color=TEAL, lw=2.0, ls="-", label="Mourabaha immobilière (MMDH)")
    ax2.plot(t3["dt"], t3["dep_tot_mmdh"], color=AMBER, lw=1.9, ls="--", label="Dépôts (DAV + invest., MMDH)")
    ax2.set_ylim(0, 62)
    ax2.set_ylabel("Encours (MMDH)")
    ax2.xaxis.set_major_locator(mdates.YearLocator(2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.set_title("B. Essor de la finance participative (2018–oct. 2026)", loc="left", pad=9, fontsize=10.3)

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.spines["right"].set_color(CRIMSON)
    ax2b.plot(t3["dt"], t3["part_mourabaha_immo_pct"], color=CRIMSON, lw=1.8, ls=":", label="Part Mourabaha / immo total (%)")
    ax2b.set_ylim(0, 14.5)
    ax2b.set_ylabel("Part dans le crédit immobilier total (%)", color=CRIMSON)
    ax2b.tick_params(axis="y", labelcolor=CRIMSON)
    ax2b.grid(False)

    last = t3.iloc[-1]
    ax2.annotate(
        f"50,3 MMDH", xy=(last["dt"], last["financements_participatifs_total_mdh"] / 1000.0),
        xytext=(pd.Timestamp("2022-11-01"), 44.5),
        arrowprops={"arrowstyle": "->", "color": NAVY, "lw": 0.9},
        fontsize=7.6, color=NAVY, fontweight="bold",
    )
    ax2b.annotate(
        f"{last['part_mourabaha_immo_pct']:.1f} %", xy=(last["dt"], last["part_mourabaha_immo_pct"]),
        xytext=(pd.Timestamp("2023-08-01"), 13.0),
        arrowprops={"arrowstyle": "->", "color": CRIMSON, "lw": 0.9},
        fontsize=7.6, color=CRIMSON, fontweight="bold",
    )

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.2)

    fig.suptitle(
        "Moteurs sectoriels du crédit en 2026-Q3 et percée structurelle de la finance participative",
        fontsize=12.4, fontweight="bold", x=0.015, ha="left", y=1.03,
    )
    fig.subplots_adjust(bottom=0.17, top=0.86)
    add_footer(
        fig,
        "Sources : Bank Al-Maghrib — Tableau 15 (branches trim., sept. 2026), Tableau 4 (banques & fenêtres participatives, oct. 2026) "
        "et Tableau 12 r08 (crédit immobilier total incluant participatif habitat). Vert : GA ≥ +11 % ; rouge : GA < 0 %."
    )
    save_fig(fig, "G15_credit_secteurs_participatif.png")


# ======================================================================
# G16 — Détenteurs de la dette intérieure / BDT (2 périmètres séparés)
# ======================================================================
def chart_g16() -> None:
    t21 = pd.read_csv(TAB_DIR / "tab_21_detenteurs_bdt_1d.csv")
    bam = t21[t21["perimetre"] == "BAM_comptes_patrimoine"].sort_values("annee")
    dtfe = t21[t21["perimetre"] == "DTFE_BDT_adjudication"].sort_values("annee")

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.6, 5.4), gridspec_kw={"width_ratios": [1.35, 0.92], "wspace": 0.24}
    )

    def plot_stacked(ax, df, lbl_ass, title, bar_w):
        yrs = df["annee"]
        p_b = df["part_banques_pct"].values
        p_o = df["part_opcvm_pct"].values
        p_a = df["part_ass_ret_pct"].values
        p_r = df["part_autres_pct"].values
        ax.bar(yrs, p_b, width=bar_w, color=NAVY, alpha=0.92, label="Banques")
        ax.bar(yrs, p_o, width=bar_w, bottom=p_b, color=TEAL, alpha=0.88, label="OPCVM")
        ax.bar(yrs, p_a, width=bar_w, bottom=p_b + p_o, color=AMBER, alpha=0.85, label=lbl_ass)
        ax.bar(yrs, p_r, width=bar_w, bottom=p_b + p_o + p_a, color="#94A3B8", alpha=0.80, label="Autres / non-résidents")
        for i, yr in enumerate(yrs):
            if yr in (2014, 2018, 2021, 2022, 2023, 2024, 2025):
                if p_b[i] >= 12:
                    ax.text(yr, p_b[i] * 0.5, f"{p_b[i]:.1f}", ha="center", va="center", color="white", fontsize=7.0, fontweight="bold")
                if p_o[i] >= 12:
                    ax.text(yr, p_b[i] + p_o[i] * 0.5, f"{p_o[i]:.1f}", ha="center", va="center", color="white", fontsize=7.0, fontweight="bold")
                if p_a[i] >= 10:
                    ax.text(yr, p_b[i] + p_o[i] + p_a[i] * 0.5, f"{p_a[i]:.1f}", ha="center", va="center", color="white", fontsize=6.5, fontweight="bold")
        ax.set_ylim(0, 108)
        ax.set_ylabel("Part dans le total (%)")
        ax.set_xticks(yrs)
        ax.tick_params(axis="x", labelsize=8.0)
        ax.set_title(title, loc="left", pad=9, fontsize=10.1)

    plot_stacked(ax1, bam, "Assurances, retraites & CDG",
                 "A. Périmètre BAM — Comptes de patrimoine\n(dette int. Trésor, OPCVM valeur marché, 845,2 MMDH en 2025)", 0.68)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=4, fontsize=7.4)

    plot_stacked(ax2, dtfe, "Assurances & retraites",
                 "B. Périmètre DTFE — BDT par adjudication\n(valeur nominale officielle, 787,3 MMDH en 2025)", 0.58)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=2, fontsize=7.4)

    fig.suptitle(
        "Structure de détention de la dette intérieure : deux périmètres distincts (OPCVM vs Banques)",
        fontsize=12.4, fontweight="bold", x=0.015, ha="left", y=1.03,
    )
    fig.subplots_adjust(bottom=0.22, top=0.83)
    add_footer(
        fig,
        "Sources : (A) BAM T03, T05, T25, T29, T30, T33 vs dette intérieure totale Trésor (macro_annuel.csv) — titres AC valorisés au marché pour les OPCVM, "
        "résidu incluant dette non négociable, BAM et non-résidents. (B) MEF/DTFE Rapports sur la Dette publique (PLF 2024–2027), BDT nominaux. Périmètres non mélangés."
    )
    save_fig(fig, "G16_detenteurs_bdt_structure.png")


# ======================================================================
# G17 — Moteurs AOR & double canal climatique / sécheresse (2x2)
# ======================================================================
def chart_g17() -> None:
    t22 = pd.read_csv(TAB_DIR / "tab_22_exterieur_climat_1d.csv")
    ext = t22[t22["bloc"] == "moteurs_aor_annuel"].copy()
    ext["yr"] = ext["categorie"].astype(int)

    t6 = pd.read_csv(DIR_1D / "06_canal_climatique_secheresse.csv")
    t6a = t6[t6["frequence"] == "annuel"].copy()
    t6a["yr"] = t6a["date"].astype(int)
    t6m = t6[t6["frequence"] == "mensuel"].copy()
    t6m["dt"] = pd.to_datetime(t6m["date"] + "-01")

    fig, axes = plt.subplots(2, 2, figsize=(13.8, 8.6), gridspec_kw={"wspace": 0.28, "hspace": 0.36})
    ax1, ax2, ax3, ax4 = axes.ravel()

    # A : AOR & couverture en mois d'importations
    ax1.bar(ext["yr"], ext["aor_mmdh"], width=0.65, color=NAVY, alpha=0.86, label="AOR fin déc. (MMDH)")
    ax1.set_ylim(0, 535)
    ax1.set_ylabel("AOR (MMDH)")
    ax1.set_title("A. Avoirs officiels de réserve et couverture (2010–2025)", loc="left", pad=8, fontsize=10.1)
    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.spines["right"].set_color(AMBER)
    ax1b.plot(ext["yr"], ext["couverture_importations_mois"], "-o", color=AMBER, lw=2.0, ms=4.2, label="Couverture (mois d'import.)")
    ax1b.axhline(5.0, color=AMBER, ls=":", lw=1.0, alpha=0.8)
    ax1b.set_ylim(2.5, 8.8)
    ax1b.set_ylabel("Mois d'importations", color="#B45309")
    ax1b.tick_params(axis="y", labelcolor="#B45309")
    ax1b.grid(False)
    ax1.text(2025, 442.9 + 14, "442,9", ha="center", va="bottom", fontsize=7.4, color=NAVY, fontweight="bold")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1b.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.3)

    # B : Croisement Voyages > MRE en 2025 + IDE net
    ax2.plot(ext["yr"], ext["recettes_voyages_mmdh"], "-o", color=TEAL, lw=2.2, ms=4.2, label="Recettes Voyages (MMDH)")
    ax2.plot(ext["yr"], ext["transferts_mre_mmdh"], "-s", color=NAVY, lw=2.1, ms=4.0, label="Transferts MRE (MMDH)")
    ax2.bar(ext["yr"], ext["ide_flux_net_mmdh"], width=0.45, color=EMERALD, alpha=0.35, label="IDE flux net (MMDH)")
    ax2.annotate(
        "Croisement 2025 :\nVoyages 138,6 > MRE 122,0",
        xy=(2025, 138.6), xytext=(2017.0, 140.0),
        arrowprops={"arrowstyle": "->", "color": TEAL, "lw": 1.0},
        fontsize=7.3, color=TEAL, fontweight="bold",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": LIGHT},
    )
    ax2.set_ylim(0, 168)
    ax2.set_ylabel("MMDH")
    ax2.set_title("B. Moteurs devises : Voyages, MRE et IDE nets", loc="left", pad=8, fontsize=10.1)
    ax2.legend(loc="upper left", fontsize=7.2)

    # C : Récoltes céréalières (seuil 50 MQx) + importations blé
    bar_cols = [CRIMSON if f == 1 else EMERALD for f in t6a["flag_annee_secheresse"]]
    ax3.bar(t6a["yr"], t6a["production_cerealiere_mqx"], width=0.66, color=bar_cols, alpha=0.82,
            label="Récolte (rouge : sécheresse <50 MQx)")
    ax3.axhline(50.0, color=CRIMSON, ls="--", lw=1.0, alpha=0.8)
    ax3.set_ylim(0, 138)
    ax3.set_xticks(range(2007, 2026, 3))
    ax3.set_ylabel("Production céréalière (MQx)")
    ax3.set_title("C. Chocs céréaliers et importations de blé (2007–2025)", loc="left", pad=8, fontsize=10.1)
    ax3b = ax3.twinx()
    ax3b.spines["top"].set_visible(False)
    ax3b.spines["right"].set_color(NAVY)
    ble = t6a.dropna(subset=["importations_cereales_mmdh"])
    ax3b.plot(ble["yr"], ble["importations_cereales_mmdh"], "D--", color=NAVY, lw=1.5, ms=4.2, label="Importations blé (MMDH)")
    ax3b.set_ylim(0, 34)
    ax3b.set_ylabel("Importations blé (MMDH)", color=NAVY)
    ax3b.tick_params(axis="y", labelcolor=NAVY)
    ax3b.grid(False)
    h1, l1 = ax3.get_legend_handles_labels()
    h2, l2 = ax3b.get_legend_handles_labels()
    ax3.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.1)

    # D : IPC alimentaire vs sous-jacent mensuels (2018-01 à 2026-08)
    ax4.plot(t6m["dt"], t6m["ipc_alimentaire_pct"], color=CRIMSON, lw=1.8, label="IPC alimentaire HCP (GA %)")
    ax4.plot(t6m["dt"], t6m["ipc_global_pct"], color=NAVY, lw=1.5, ls="--", label="IPC global HCP (GA %)")
    ax4.plot(t6m["dt"], t6m["ipc_sous_jacent_pct"], color=TEAL, lw=1.8, label="Inflation sous-jacente BAM (GA %)")
    ax4.axhline(0, color="#334155", lw=0.7)
    ax4.axhline(2.0, color=SLATE, ls=":", lw=0.9)
    ax4.xaxis.set_major_locator(mdates.YearLocator(2))
    ax4.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax4.set_ylim(-3.5, 22.5)
    ax4.set_ylabel("Glissement annuel (%)")
    ax4.set_title("D. Canal prix : IPC alimentaire vs sous-jacent (2018–2026)", loc="left", pad=8, fontsize=10.1)
    ax4.legend(loc="upper left", fontsize=7.3)

    fig.suptitle(
        "Moteurs externes des AOR et double canal climatique (choc céréalier et inflation alimentaire)",
        fontsize=12.6, fontweight="bold", x=0.015, ha="left", y=0.985,
    )
    fig.subplots_adjust(bottom=0.09, top=0.90)
    add_footer(
        fig,
        "Sources : Office des Changes (Voyages, MRE, IDE), BAM (AOR, Rapports annuels 2007–2025, inflation sous-jacente), HCP (IPC i_i4166 Base 2017). "
        "Sécheresse = récolte < 50 MQx ou VA agricole < −5 % (7 années sur 19 : 2007, 2016, 2020, 2022, 2024, 2025 + 2019 VA agri −5,8 %)."
    )
    save_fig(fig, "G17_aor_moteurs_canal_climatique.png")


# ======================================================================
# G18 — Benchmark international (hors cash/M3) & chantiers 2026–2030
# ======================================================================
def chart_g18() -> None:
    t23 = pd.read_csv(TAB_DIR / "tab_23_benchmark_chantiers_1d.csv")
    bm = t23[t23["bloc"] == "benchmark_latest"].copy()
    ch = t23[(t23["bloc"] == "chantiers_2026_2030") & (t23["categorie_perimetre"] == "programme_sectoriel_chiffre")].copy()

    fig = plt.figure(figsize=(14.0, 8.8))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.12], wspace=0.30, hspace=0.40)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, :])

    # A : Crédit privé / PIB (% PIB) avec annee_ref explicite
    cr = bm[bm["categorie_perimetre"] == "credit_prive_pct_pib"].sort_values("valeur_ou_enveloppe", ascending=True).reset_index(drop=True)
    y1 = np.arange(len(cr))
    c1 = [CRIMSON if c == "MAR" else (SLATE if c in ("MEA", "MNA", "EMU") else TEAL) for c in cr["pays_code"]]
    ax1.barh(y1, cr["valeur_ou_enveloppe"], height=0.62, color=c1, alpha=0.88)
    for i, r in cr.iterrows():
        ax1.text(r["valeur_ou_enveloppe"] + 1.4, i, f"{r['valeur_ou_enveloppe']:.1f} % ({r['annee_ref_ou_horizon']})",
                 va="center", ha="left", fontsize=7.5, color=CRIMSON if r["pays_code"] == "MAR" else NAVY,
                 fontweight="bold" if r["pays_code"] == "MAR" else "normal")
    short_name = {
        "MEA": "MEA — MENA (tous rev.)",
        "MNA": "MNA — MENA (en dév.)",
        "EMU": "EMU — Zone euro",
    }
    ax1.set_yticks(y1)
    ax1.set_yticklabels([short_name.get(r["pays_code"], f"{r['pays_code']} — {r['label'].split(' (')[0]}") for _, r in cr.iterrows()], fontsize=7.9)
    ax1.set_xlim(0, 114)
    ax1.set_xlabel("% du PIB")
    ax1.set_title("A. Profondeur du crédit privé (WDI, annee_ref exacte)", loc="left", pad=8, fontsize=10.1)

    # B : NPL vs Couverture provisions (IMF FSIC) avec LTD & annee_ref annotés
    npl = bm[bm["categorie_perimetre"] == "taux_ces_npl_pct"][["pays_code", "valeur_ou_enveloppe", "annee_ref_ou_horizon"]].rename(
        columns={"valeur_ou_enveloppe": "npl", "annee_ref_ou_horizon": "yr_npl"}
    )
    cov = bm[bm["categorie_perimetre"] == "couverture_provisions_npl_pct"][["pays_code", "valeur_ou_enveloppe"]].rename(
        columns={"valeur_ou_enveloppe": "cov"}
    )
    ltd = bm[bm["categorie_perimetre"] == "ratio_ltd_pct"][["pays_code", "valeur_ou_enveloppe", "annee_ref_ou_horizon"]].rename(
        columns={"valeur_ou_enveloppe": "ltd", "annee_ref_ou_horizon": "yr_ltd"}
    )
    sc = npl.merge(cov, on="pays_code").merge(ltd, on="pays_code")
    for _, r in sc.iterrows():
        is_mar = r["pays_code"] == "MAR"
        ax2.scatter(r["npl"], r["cov"], s=r["ltd"] * 1.45, color=CRIMSON if is_mar else TEAL,
                    alpha=0.88 if is_mar else 0.72, edgecolors=NAVY, lw=1.3 if is_mar else 0.8, zorder=4)
        dx, dy, ha = 0.20, 1.5, "left"
        if r["pays_code"] == "MAR":
            dx, dy, ha = -0.22, -4.8, "right"
        elif r["pays_code"] == "ESP":
            dx, dy, ha = 0.24, 2.2, "left"
        elif r["pays_code"] == "FRA":
            dx, dy, ha = -0.20, -4.2, "right"
        elif r["pays_code"] == "ITA":
            dx, dy, ha = 0.24, -4.0, "left"
        ax2.text(
            r["npl"] + dx, r["cov"] + dy,
            f"{r['pays_code']} ({r['yr_npl']})\nLTD {r['ltd']:.0f} %",
            fontsize=7.0, color=CRIMSON if is_mar else "#1E293B",
            fontweight="bold" if is_mar else "normal", ha=ha, va="center",
        )
    ax2.set_xlim(1.0, 9.6)
    ax2.set_ylim(25, 84)
    ax2.set_xlabel("Taux de NPL / CES (%) — IMF Core FSI")
    ax2.set_ylabel("Couverture par provisions (%)")
    ax2.set_title("B. NPL vs couverture provisions (taille bulle = LTD %)", loc="left", pad=8, fontsize=10.1)
    ax2.text(0.98, 0.04, "Hors TUN/EGY (absents d'IMF FSIC)\nLTD 2021 GFDD : TUN 126 %, EGY 37 %",
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=6.7, color=SLATE,
             bbox={"boxstyle": "round,pad=0.25", "fc": "#F8FAFC", "ec": LIGHT})

    # C : Programmes sectoriels chiffrés 2026–2030 (EEP macro non additionnée)
    ch = ch.sort_values("valeur_ou_enveloppe", ascending=True).reset_index(drop=True)
    y3 = np.arange(len(ch))
    bar_c3 = [EMERALD if "hydrogène" in lbl.lower() else (TEAL if "pnaepi" in lbl.lower() or "onee" in lbl.lower() else NAVY) for lbl in ch["label"]]
    short_lbls = [
        lbl.replace("Mise à niveau des grands stades nationaux (CAN / Mondial 2030 — phase 1)", "Mise à niveau grands stades (ph. 1)")
           .replace("Programme ferroviaire 2024–2030 (incl. LGV Kénitra–Marrakech 430 km)", "Rail & LGV Kénitra–Marrakech")
           .replace("RER Tanger–Tétouan, desserte ferroviaire Nador West Med & modernisation lignes", "RER Tanger–Tétouan & rail NWM")
           .replace("Programme aéroportuaire ONDA 2030 (capacité 80 M passagers)", "Aéroports ONDA 2030 (80 M pass.)")
           .replace("PNAEPI 2020–2027 (barrages, interconnexions, dessalement, irrigation)", "PNAEPI 2020–2027 (Eau / Dessalement)")
           .replace("Plan d'équipement ONEE 2025–2030 (49,9 Électricité + 22,4 Eau)", "Plan ONEE 2025–2030 (Élec. + Eau)")
           .replace("Offre Maroc pour l'hydrogène vert (premiers projets présélectionnés)", "Offre Maroc Hydrogène vert (privé/cons.)")
           .replace("Nouveau Port de Dakhla Atlantique", "Port Dakhla Atlantique")
        for lbl in ch["label"]
    ]
    ax3.barh(y3, ch["valeur_ou_enveloppe"], height=0.62, color=bar_c3, alpha=0.88)
    for i, r in ch.iterrows():
        ax3.text(r["valeur_ou_enveloppe"] + 4.5, i,
                 f"{r['valeur_ou_enveloppe']:.1f} MMDH  ({r['annee_ref_ou_horizon']})",
                 va="center", ha="left", fontsize=7.8, color=NAVY, fontweight="bold")
    ax3.set_yticks(y3)
    ax3.set_yticklabels(short_lbls, fontsize=8.4)
    ax3.set_xlim(0, 395)
    ax3.set_xlabel("Enveloppe pluriannuelle annoncée (MMDH)")
    ax3.set_title("C. Grands chantiers structurants 2026–2030 (enveloppes officielles, non sommées)", loc="left", pad=8, fontsize=10.2)
    ax3.text(
        0.99, 0.08,
        "Référence macro séparée (non additionnable — risque double comptage) :\n"
        "• Investissements cumulés EEP 2026–2028 = 506,2 MMDH (DEPP PLF 2026)\n"
        "Programmes sans enveloppe consolidée unique (NA dans PLF 2027) :\n"
        "• Grand Stade Hassan II • Nador West Med (global) • Zones logistiques 750 ha",
        transform=ax3.transAxes, ha="right", va="bottom", fontsize=7.2, color="#334155",
        bbox={"boxstyle": "round,pad=0.38", "fc": "#F8FAFC", "ec": LIGHT, "lw": 0.9},
    )

    fig.suptitle(
        "Positionnement international du système bancaire marocain et grands chantiers d'investissement 2026–2030",
        fontsize=12.5, fontweight="bold", x=0.015, ha="left", y=0.985,
    )
    fig.subplots_adjust(bottom=0.09, top=0.90)
    add_footer(
        fig,
        "Sources : (A) Banque mondiale WDI (FS.AST.PRVT.GD.ZS). (B) FMI SDMX 3.0 Core/Additional FSI (hors cash/M3, disponible uniquement pour MAR : 23,7 % en 2025). "
        "(C) MEF / Notes de présentation PLF 2026–2027, DEPP Synthèse EEP PLF 2026, Portail du Gouvernement (Offre Maroc)."
    )
    save_fig(fig, "G18_benchmark_international_chantiers.png")


def main() -> None:
    print("=== Sprint 1D-2 — Génération des graphiques G14–G18 ===")
    chart_g14()
    chart_g15()
    chart_g16()
    chart_g17()
    chart_g18()


if __name__ == "__main__":
    main()
