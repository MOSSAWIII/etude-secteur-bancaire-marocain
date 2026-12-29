#!/usr/bin/env python3
"""
Sprint 1E-POLISH — Refonte éditoriale des graphiques de la Partie 1 (E1 à E9).

Standard A4 portrait (Google Docs, ~16 cm de largeur utile) :
    - Ratios équilibrés (~1,80:1 à 1,92:1) et typographie relevée (+1 à +1,5 pt).
    - Zéro tick fantôme « 2028 » (ticks X explicites arrêtés à 2026).
    - 100 % data-driven (lecture seule sur 02_clean/ et 04_outputs/partie1_macro/tables/).
    - Sortie isolée dans 04_outputs/partie1_macro/figures_editorial/.
    - Aucun chemin local privé.
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

# ======================================================================
# Chemins relatifs (zéro chemin local privé)
# ======================================================================
ROOT = Path(__file__).resolve().parents[2]
DIR_CLEAN = ROOT / "02_clean" / "partie1_macro"
DIR_1D = ROOT / "02_clean" / "partie1_enrichissement"
TAB_DIR = ROOT / "04_outputs" / "partie1_macro" / "tables"
OUT_DIR = ROOT / "04_outputs" / "partie1_macro" / "figures_editorial"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ======================================================================
# Charte graphique éditoriale unifiée (standard A4 portrait)
# ======================================================================
NAVY = "#1B365D"      # Couleur principale (Maroc / série centrale)
BRICK = "#B83A2D"     # Accent 1 (risque / stress / Baissier / passif DAT / BDT 10A)
TEAL = "#0E7490"      # Accent 2 (provisions / OPCVM / Voyages / Mourabaha / Haussier)
AMBER = "#C27803"     # Accent tertiaire discret (Ménages lorsque 3e courbe)
SLATE = "#475569"     # Texte secondaire / contexte
MUTED = "#94A3B8"     # Séries de contexte / pairs
LIGHT = "#CBD5E1"     # Barres neutres / cadres fins
PALE = "#E2E8F0"      # Barres d'arrière-plan (AOR)
GRID = "#E5E7EB"      # Grille horizontale légère
BG_BAND = "#F1F5F9"   # Bandeau discret (Covid, notes)
INK = "#0F172A"       # Titre principal / encre foncée

mpl.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "Calibri", "Arial", "DejaVu Sans"],
    "font.size": 9.8,
    "axes.titlesize": 10.6,
    "axes.titleweight": "bold",
    "axes.titlecolor": INK,
    "axes.labelsize": 9.2,
    "axes.labelcolor": SLATE,
    "xtick.labelsize": 8.8,
    "ytick.labelsize": 8.8,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "axes.edgecolor": LIGHT,
    "axes.linewidth": 0.75,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "grid.alpha": 0.9,
    "axes.axisbelow": True,
    "axes.unicode_minus": False,
    "legend.frameon": False,
    "legend.fontsize": 8.4,
})


def fr(val: float, dec: int = 1, signed: bool = False) -> str:
    """Formatage numérique à la française (virgule décimale, espace fine)."""
    fmt = f"{{:{'+' if signed else ''},.{dec}f}}"
    s = fmt.format(val).replace(",", "\u202f").replace(".", ",")
    return s.replace("-", "\u2212")


CAPTIONS: list[dict[str, object]] = []


def register_caption(
    code: str,
    filename: str,
    title: str,
    subtitle: str,
    reading_notes: list[str],
    sources: str,
) -> None:
    CAPTIONS.append({
        "code": code,
        "filename": filename,
        "title": title,
        "subtitle": subtitle,
        "reading_notes": reading_notes,
        "sources": sources,
    })


def write_captions_md() -> None:
    out_md = OUT_DIR / "captions_editorial_p1.md"
    lines = [
        "# Légendes éditoriales — Partie 1 (Graphiques `E1` à `E9`)",
        "",
        "Fichier généré automatiquement par `03_scripts/partie1_macro/17_charts_editorial_p1.py`.",
        "Les PNG de ce dossier sont volontairement **épurés** (sans titre global, sous-titre, filet supérieur ni pied de sources) pour être insérés tels quels dans Google Docs ; les métadonnées ci-dessous sont prêtes à copier-coller en texte natif.",
        "",
    ]
    for cap in CAPTIONS:
        lines.append(f"## {cap['code']} — {cap['title']}")
        lines.append("")
        lines.append(f"- **Fichier** : `{cap['filename']}`")
        lines.append(f"- **Titre** : {cap['title']}")
        lines.append(f"- **Sous-titre** : {cap['subtitle']}")
        notes = cap["reading_notes"]
        if isinstance(notes, list) and notes:
            lines.append("- **Notes de lecture** :")
            for n in notes:
                lines.append(f"  - {n}")
        lines.append(f"- **Sources** : {cap['sources']}")
        lines.append("")
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"[OK] captions_editorial_p1.md ({out_md.stat().st_size:,} B)")


def save_editorial(fig: mpl.figure.Figure, filename: str) -> None:
    out_path = OUT_DIR / filename
    fig.savefig(out_path, dpi=300, bbox_inches="tight", pad_inches=0.18, facecolor="white")
    plt.close(fig)
    print(f"[OK] {filename} ({out_path.stat().st_size:,} B)")


def style_barh_ax(ax: mpl.axes.Axes) -> None:
    ax.grid(True, axis="x", color=GRID, linewidth=0.6, alpha=0.9)
    ax.grid(False, axis="y")
    ax.spines["left"].set_color(LIGHT)
    ax.spines["bottom"].set_color(LIGHT)
    ax.tick_params(axis="y", length=0)


# ======================================================================
# E1 — Positionnement international du secteur bancaire marocain
# ======================================================================
def chart_e1() -> None:
    t23 = pd.read_csv(TAB_DIR / "tab_23_benchmark_chantiers_1d.csv")
    bm = t23[t23["bloc"] == "benchmark_latest"].copy()
    bm["annee_int"] = bm["annee_ref_ou_horizon"].astype(int)

    b_raw = pd.read_csv(DIR_1D / "07_benchmark_international.csv")
    mar_cash_row = (
        b_raw[(b_raw["pays_code"] == "MAR") & (b_raw["indicateur"] == "cash_pct_m3")]
        .sort_values("annee_ref")
        .iloc[-1]
    )

    short_labels = {
        "MAR": "Maroc",
        "ZAF": "Afrique du Sud",
        "EMU": "Zone euro",
        "TUN": "Tunisie",
        "MEA": "MENA (tous rev.)",
        "MNA": "MENA (en dév.)",
        "TUR": "Turquie",
        "EGY": "Égypte",
        "ESP": "Espagne",
        "FRA": "France",
        "ITA": "Italie",
        "DEU": "Allemagne",
    }

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.6, 5.20), gridspec_kw={"width_ratios": [1.0, 1.16], "wspace": 0.27}
    )

    # Panneau A : Crédit privé / PIB
    cp = bm[bm["categorie_perimetre"] == "credit_prive_pct_pib"].copy()
    cp = cp.sort_values("valeur_ou_enveloppe", ascending=True).reset_index(drop=True)
    y = np.arange(len(cp))
    bar_colors = [NAVY if c == "MAR" else LIGHT for c in cp["pays_code"]]
    ax1.barh(y, cp["valeur_ou_enveloppe"], height=0.60, color=bar_colors, edgecolor="none")
    for i, r in cp.iterrows():
        is_mar = r["pays_code"] == "MAR"
        ax1.text(
            r["valeur_ou_enveloppe"] + 1.5, i,
            f"{fr(r['valeur_ou_enveloppe'], 1)} %",
            va="center", ha="left",
            fontsize=8.7, fontweight="bold" if is_mar else "normal",
            color=NAVY if is_mar else SLATE,
        )
    ax1.set_yticks(y)
    ax1.set_yticklabels([
        f"{short_labels.get(c, c)} ({yr})" for c, yr in zip(cp["pays_code"], cp["annee_int"])
    ], fontsize=8.8)
    for tick_lbl, code in zip(ax1.get_yticklabels(), cp["pays_code"]):
        if code == "MAR":
            tick_lbl.set_fontweight("bold")
            tick_lbl.set_color(NAVY)
    ax1.set_xlim(0, 108)
    ax1.set_xlabel("% du PIB")
    ax1.set_title("A. Profondeur du crédit au secteur privé", loc="left", pad=10)
    style_barh_ax(ax1)

    # Panneau B : NPL vs Couverture (taille = LTD)
    npl = bm[bm["categorie_perimetre"] == "taux_ces_npl_pct"][["pays_code", "valeur_ou_enveloppe", "annee_int"]].rename(
        columns={"valeur_ou_enveloppe": "npl", "annee_int": "yr_npl"}
    )
    cov = bm[bm["categorie_perimetre"] == "couverture_provisions_npl_pct"][["pays_code", "valeur_ou_enveloppe"]].rename(
        columns={"valeur_ou_enveloppe": "cov"}
    )
    ltd = bm[bm["categorie_perimetre"] == "ratio_ltd_pct"][["pays_code", "valeur_ou_enveloppe", "annee_int"]].rename(
        columns={"valeur_ou_enveloppe": "ltd", "annee_int": "yr_ltd"}
    )
    sc = npl.merge(cov, on="pays_code").merge(ltd, on="pays_code")

    for _, r in sc.iterrows():
        is_mar = r["pays_code"] == "MAR"
        ax2.scatter(
            r["npl"], r["cov"],
            s=r["ltd"] * 2.55,
            color=NAVY if is_mar else MUTED,
            alpha=0.90 if is_mar else 0.54,
            edgecolors="white", linewidth=1.25, zorder=4 if is_mar else 3,
        )

    # Annotations directes recalibrées pour 11,6 × 6,05 avec lignes de rappel contrastées
    ann_cfg = {
        "MAR": (-16, -24, "right", "top", False),
        "TUR": (15, 0, "left", "center", False),
        "ZAF": (16, 12, "left", "center", True),
        "ESP": (24, 24, "left", "center", True),
        "FRA": (38, 12, "left", "center", True),
        "ITA": (30, -17, "left", "center", True),
        "DEU": (20, -2, "left", "center", True),
    }
    for _, r in sc.iterrows():
        c = r["pays_code"]
        dx, dy, ha, va, use_arrow = ann_cfg[c]
        yr_txt = f"{int(r['yr_npl'])}"
        lbl = f"{short_labels[c]} ({yr_txt})\nLTD {fr(r['ltd'], 0)} %"
        is_mar = c == "MAR"
        ax2.annotate(
            lbl,
            xy=(r["npl"], r["cov"]),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha, va=va,
            fontsize=8.3 if is_mar else 7.9,
            fontweight="bold" if is_mar else "normal",
            color=NAVY if is_mar else SLATE,
            arrowprops={
                "arrowstyle": "-",
                "color": "#64748B",
                "lw": 0.95,
                "shrinkA": 2,
                "shrinkB": 6,
            } if use_arrow else None,
            zorder=5,
        )

    ax2.set_xlim(0.7, 9.4)
    ax2.set_ylim(25, 84)
    ax2.set_xlabel("Taux de créances douteuses / NPL (%)")
    ax2.set_ylabel("Couverture par provisions (%)")
    ax2.set_title("B. Sinistralité, provisionnement et ratio LTD (taille)", loc="left", pad=10)
    ax2.text(
        0.98, 0.035,
        "Taille des bulles proportionnelle au ratio crédits/dépôts (LTD).\n"
        "Les quatre économies de la zone euro servent de repère mature.",
        transform=ax2.transAxes, ha="right", va="bottom",
        fontsize=7.7, color=SLATE,
        bbox={"boxstyle": "round,pad=0.32", "fc": BG_BAND, "ec": "none"},
    )

    register_caption(
        "E1",
        "E1_benchmark_international.png",
        "Positionnement international du secteur bancaire marocain",
        "Profondeur du crédit privé (% du PIB), sinistralité (NPL, %), couverture par provisions (%) et ratio crédits/dépôts (LTD, taille des bulles) — dernière année disponible par pays",
        [
            "Chaque pays et indicateur affiche sa propre année de référence (aucun millésime récent estampé sur une donnée plus ancienne).",
            f"Le ratio cash/M3 n'est pas tracé en comparatif faute de données homogènes pour les pairs (Maroc : {fr(mar_cash_row['valeur'], 1)} % en {int(mar_cash_row['annee_ref'])}).",
            "Les quatre économies de la zone euro (Allemagne, Espagne, France, Italie) servent de repère de marché bancaire mature.",
        ],
        "Banque mondiale (WDI), FMI (FSI) et Bank Al-Maghrib.",
    )
    fig.subplots_adjust(top=0.905, bottom=0.125)
    save_editorial(fig, "E1_benchmark_international.png")


# ======================================================================
# E2 — Cycle long du crédit bancaire et moteurs sectoriels en 2026
# ======================================================================
def chart_e2() -> None:
    t11 = pd.read_csv(TAB_DIR / "tab_11_cycles_credit_epargne.csv")
    t11_a = t11[t11["frequence"] == "annuel"].copy()
    t11_a["yr"] = t11_a["periode"].astype(int)
    t11_q = t11[t11["frequence"] == "trimestriel"].copy()
    q_last = t11_q.dropna(subset=["credit_pib_pct"]).iloc[-1]

    t20 = pd.read_csv(TAB_DIR / "tab_20_secteurs_participatif_1d.csv")
    br = t20[(t20["bloc"] == "branches_2026Q3") & (~t20["label"].isin(["Total", "Services/Autres"]))].copy()
    br = br.sort_values("encours_mdh", ascending=True).reset_index(drop=True)
    sa = t20[t20["label"] == "Services/Autres"].iloc[0]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 5.30), gridspec_kw={"width_ratios": [1.08, 1.12], "wspace": 0.36}
    )

    # Panneau A : Crédit / PIB long terme
    yrs = t11_a["yr"]
    val = t11_a["credit_pib_pct"]
    tr = t11_a["credit_pib_trend_hp"]

    ax1.fill_between(yrs, val, tr, color=NAVY, alpha=0.09, zorder=1)
    ax1.plot(yrs, tr, ls="--", color=MUTED, lw=1.5, zorder=2)
    ax1.plot(yrs, val, color=NAVY, lw=2.3, zorder=3)

    x_q2 = 2025.5
    y_q2 = float(q_last["credit_pib_pct"])
    ax1.plot([2025, x_q2], [float(val.iloc[-1]), y_q2], ls=":", color=TEAL, lw=1.6, zorder=3)
    ax1.scatter([x_q2], [y_q2], color=TEAL, s=46, zorder=5, edgecolors="white", linewidth=0.9)

    r01 = t11_a[t11_a["yr"] == 2001].iloc[0]
    r20 = t11_a[t11_a["yr"] == 2020].iloc[0]
    r22 = t11_a[t11_a["yr"] == 2022].iloc[0]
    r25 = t11_a[t11_a["yr"] == 2025].iloc[0]
    ax1.scatter(
        [2001, 2020, 2022, 2025],
        [r01["credit_pib_pct"], r20["credit_pib_pct"], r22["credit_pib_pct"], r25["credit_pib_pct"]],
        color=NAVY, s=26, zorder=4,
    )

    ax1.annotate(
        f"2001\n{fr(r01['credit_pib_pct'], 1)} %",
        xy=(2001, r01["credit_pib_pct"]), xytext=(2001.2, 48.5),
        fontsize=8.1, color=SLATE, ha="left",
        arrowprops={"arrowstyle": "-", "color": "#64748B", "lw": 0.8},
    )
    ax1.annotate(
        f"Covid 2020 : {fr(r20['credit_pib_pct'], 1)} %",
        xy=(2020, r20["credit_pib_pct"]), xytext=(2015.8, 86.4),
        fontsize=8.0, color=SLATE, ha="center",
        arrowprops={"arrowstyle": "-", "color": "#64748B", "lw": 0.8},
    )
    ax1.annotate(
        f"2022 : {fr(r22['credit_pib_pct'], 1)} %",
        xy=(2022, r22["credit_pib_pct"]), xytext=(2022.5, 84.5),
        fontsize=8.1, color=NAVY, fontweight="bold", ha="left",
        arrowprops={"arrowstyle": "-", "color": "#64748B", "lw": 0.8},
    )
    # Extrémité droite fortement aérée (2025 / T2 2026 / Tendance HP)
    ax1.annotate(
        f"2025 : {fr(r25['credit_pib_pct'], 1)} %",
        xy=(2025, r25["credit_pib_pct"]), xytext=(2023.4, 60.5),
        fontsize=8.0, color=NAVY, ha="center",
        arrowprops={"arrowstyle": "-", "color": "#64748B", "lw": 0.8},
    )
    ax1.annotate(
        f"T2 2026\n{fr(y_q2, 1)} %",
        xy=(x_q2, y_q2), xytext=(2026.9, 71.0),
        fontsize=8.3, fontweight="bold", color=TEAL, va="center", ha="left",
        arrowprops={"arrowstyle": "-", "color": TEAL, "lw": 0.85, "shrinkB": 4},
    )
    ax1.annotate(
        "Tendance HP\n(λ = 100)",
        xy=(2025, float(tr.iloc[-1])), xytext=(2026.3, 80.0),
        fontsize=7.7, color="#64748B", va="center", ha="left",
        arrowprops={"arrowstyle": "-", "color": "#94A3B8", "lw": 0.75},
    )

    ax1.set_xlim(2000.2, 2031.2)
    ax1.set_ylim(32, 91)
    ax1.set_xticks([2001, 2005, 2010, 2015, 2020, 2025])
    ax1.set_ylabel("% du PIB")
    ax1.set_title("A. Cycle long du crédit bancaire / PIB (2001–T2 2026)", loc="left", pad=10)

    # Panneau B : 7 branches productives (T3 2026)
    y = np.arange(len(br))
    colors = [BRICK if g < 0 else (TEAL if g >= 10 else NAVY) for g in br["croiss_ga_pct"]]
    ax2.barh(y, br["encours_mdh"] / 1000.0, height=0.60, color=colors, alpha=0.92)
    for i, r in br.iterrows():
        v = r["encours_mdh"] / 1000.0
        ga = r["croiss_ga_pct"]
        c_txt = BRICK if ga < 0 else (TEAL if ga >= 10 else NAVY)
        ax2.text(
            v + 2.6, i,
            f"{fr(v, 1)} MMDH ({fr(ga, 1, signed=True)} %)",
            va="center", ha="left", fontsize=8.0, color=c_txt, fontweight="bold",
        )
    ax2.set_yticks(y)
    ax2.set_yticklabels(br["label"], fontsize=8.6)
    ax2.set_xlim(0, 212)
    ax2.set_xlabel("Encours à fin sept. 2026 (MMDH)")
    ax2.set_title("B. Sept branches productives (T3 2026, GA)", loc="left", pad=10)
    style_barh_ax(ax2)

    leg_handles = [
        Patch(facecolor=TEAL, label="Croissance ≥ +10 %"),
        Patch(facecolor=NAVY, label="0 % à +10 %"),
        Patch(facecolor=BRICK, label="Repli"),
    ]
    ax2.legend(handles=leg_handles, loc="center right", bbox_to_anchor=(0.99, 0.37), fontsize=7.9, ncol=1)

    ax2.text(
        0.99, 0.025,
        f"Hors graphique : « Services/Autres »\n"
        f"{fr(sa['encours_mdh']/1000.0, 1)} MMDH ({fr(sa['part_total_pct'], 1)} % du total,\n"
        f"{fr(sa['croiss_ga_pct'], 1, signed=True)} % GA) : ménages, ASF\n"
        f"et collectivités locales.",
        transform=ax2.transAxes, ha="right", va="bottom",
        fontsize=7.6, color=SLATE,
        bbox={"boxstyle": "round,pad=0.32", "fc": BG_BAND, "ec": LIGHT, "lw": 0.65},
    )

    register_caption(
        "E2",
        "E2_cycle_credit_et_secteurs_2026.png",
        "Cycle long du crédit bancaire et moteurs sectoriels en 2026",
        "Ratio crédit bancaire / PIB (2001–T2 2026, %) et encours des sept branches productives à fin sept. 2026 (MMDH, glissement annuel)",
        [
            f"Écart de périmètre avec E1 : le crédit bancaire / PIB BAM-HCP Base 2014 s'établit à {fr(r25['credit_pib_pct'], 1)} % en 2025, contre 78,6 % en définition WDI (crédit au secteur privé incluant les sociétés de financement).",
            f"Le point terminal T2 2026 ({fr(y_q2, 1)} %) est calculé sur PIB nominal annualisé (4 trimestres glissants).",
            f"Le poste « Services/Autres » est exclu du panneau B : il atteint {fr(sa['encours_mdh']/1000.0, 1)} MMDH ({fr(sa['part_total_pct'], 1)} % du total, {fr(sa['croiss_ga_pct'], 1, signed=True)} % GA) car il englobe les ménages, les ASF et les collectivités locales.",
        ],
        "Bank Al-Maghrib (Statistiques monétaires, T15), HCP (Base 2014) et Banque mondiale (WDI, PIB 2001–2013).",
    )
    fig.subplots_adjust(top=0.905, bottom=0.125)
    save_editorial(fig, "E2_cycle_credit_et_secteurs_2026.png")


# ======================================================================
# E3 — Qualité d'actifs : ventilation CES et risque net non provisionné
# ======================================================================
def chart_e3() -> None:
    t19 = pd.read_csv(TAB_DIR / "tab_19_ces_risque_net_1d.csv")

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 5.30), gridspec_kw={"width_ratios": [1.08, 1.12], "wspace": 0.30}
    )

    yrs = t19["annee"]
    ax1.axvspan(2019.65, 2020.35, color=BG_BAND, zorder=0)
    ax1.text(2020.0, 12.05, "Covid", ha="center", va="top", fontsize=7.8, color=MUTED)

    ax1.plot(yrs, t19["taux_ces_entreprises_pct"], "--o", color=BRICK, lw=1.9, ms=4.5, label="ENF — Étab. de crédit (EC)")
    ax1.plot(yrs, t19["taux_ces_menages_pct"], "--s", color=AMBER, lw=1.9, ms=4.2, label="Ménages — Étab. de crédit (EC)")
    ax1.plot(yrs, t19["taux_ces_global_pct"], "-^", color=NAVY, lw=2.5, ms=5.0, label="Global — Banques seules")

    r25 = t19[t19["annee"] == 2025].iloc[0]
    ax1.text(2025.28, r25["taux_ces_entreprises_pct"], f"ENF (EC)\n{fr(r25['taux_ces_entreprises_pct'], 1)} %",
             color=BRICK, fontsize=8.0, fontweight="bold", va="center", ha="left", linespacing=0.98)
    ax1.text(2025.28, r25["taux_ces_menages_pct"] - 0.12, f"Ménages (EC)\n{fr(r25['taux_ces_menages_pct'], 1)} %",
             color=AMBER, fontsize=8.0, fontweight="bold", va="center", ha="left", linespacing=0.98)
    ax1.text(2025.28, r25["taux_ces_global_pct"], f"Global Banques\n{fr(r25['taux_ces_global_pct'], 1)} %",
             color=NAVY, fontsize=8.0, fontweight="bold", va="center", ha="left", linespacing=0.98)

    ax1.set_xlim(2013.6, 2029.1)
    ax1.set_ylim(4.0, 12.4)
    ax1.set_xticks(range(2014, 2026, 2))
    ax1.set_ylabel("Taux des créances en souffrance (%)")
    ax1.set_title("A. Sinistralité par segment (EC vs Banques)", loc="left", pad=10)
    ax1.legend(loc="lower left", bbox_to_anchor=(0.015, 0.17), fontsize=7.8, ncol=1)

    ax1.text(
        0.02, 0.022,
        "ENF et Ménages portent sur les EC (banques + sociétés\n"
        "de financement). Le taux global Banques (8,3 %) exclut ces\n"
        "sociétés et intègre les crédits ASF / secteur public (défaut ≈ 0 %).",
        transform=ax1.transAxes, ha="left", va="bottom",
        fontsize=7.3, color=SLATE, linespacing=1.22,
        bbox={"boxstyle": "round,pad=0.28", "fc": BG_BAND, "ec": LIGHT, "lw": 0.6},
    )

    # Panneau B : Plafond axe droit relevé à 80 % pour décoller nettement la courbe des barres
    sub = t19.dropna(subset=["provisions_ces_mdh", "risque_net_non_provisionne_mdh"]).copy()
    sy = sub["annee"]
    prov = sub["provisions_ces_mdh"] / 1000.0
    rnet = sub["risque_net_non_provisionne_mdh"] / 1000.0

    ax2.bar(sy, prov, width=0.60, color=TEAL, alpha=0.90, label="Provisions constituées (MMDH)")
    ax2.bar(sy, rnet, width=0.60, bottom=prov, color=BRICK, alpha=0.86, label="Risque net non provisionné (MMDH)")

    for y, p, rn in zip(sy, prov, rnet):
        if y in (2018, 2020, 2022, 2024, 2025):
            ax2.text(y, p * 0.44, fr(p, 1), ha="center", va="center", color="white", fontsize=7.7, fontweight="bold")
            lbl_rn = f"net\n{fr(rn, 1)}" if y == 2025 else fr(rn, 1)
            ax2.text(y, p + rn * 0.49, lbl_rn, ha="center", va="center", color="white",
                     fontsize=7.3, fontweight="bold", linespacing=0.92)

    ax2.set_ylim(0, 152)
    ax2.set_ylabel("Encours CES (MMDH, base sociale Banques)")
    ax2.set_xticks(sy)
    ax2.set_title("B. Coussin de provisions et risque net (2018–2025)", loc="left", pad=10)

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.spines["left"].set_visible(False)
    ax2b.spines["right"].set_color(NAVY)
    ax2b.spines["right"].set_linewidth(0.75)
    ax2b.plot(sy, sub["taux_couverture_provisions_global_pct"], "-o", color=NAVY, lw=2.1, ms=4.8,
              label="Couverture globale (%, éch. dr.)", zorder=5)
    r18 = sub[sub["annee"] == 2018].iloc[0]
    ax2b.text(2018, r18["taux_couverture_provisions_global_pct"] + 1.35,
              f"{fr(r18['taux_couverture_provisions_global_pct'], 0)} %",
              ha="center", va="bottom", fontsize=7.9, color=NAVY, fontweight="bold")
    ax2b.text(2025, r25["taux_couverture_provisions_global_pct"] + 1.35,
              f"{fr(r25['taux_couverture_provisions_global_pct'], 0)} %",
              ha="center", va="bottom", fontsize=8.0, color=NAVY, fontweight="bold")
    ax2b.set_ylim(30, 80)
    ax2b.set_yticks([30, 40, 50, 60, 70, 80])
    ax2b.set_ylabel("Taux de couverture global (%)", color=NAVY)
    ax2b.tick_params(axis="y", labelcolor=NAVY)
    ax2b.grid(False)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=7.7, ncol=1)

    ax2.text(
        0.98, 0.97,
        f"Couverture 2025 :\nENF {fr(r25['taux_couverture_entreprises_pct'], 0)} % · Ménages {fr(r25['taux_couverture_menages_pct'], 0)} %",
        transform=ax2.transAxes, ha="right", va="top", fontsize=7.6, color=SLATE,
        bbox={"boxstyle": "round,pad=0.28", "fc": BG_BAND, "ec": "none"},
    )

    register_caption(
        "E3",
        "E3_qualite_actifs_risque_net.png",
        "Qualité d'actifs : sinistralité par segment et risque net non provisionné",
        "Taux de créances en souffrance (2014–2025, %) et coussin de provisions des banques (2018–2025, MMDH et % de couverture, base sociale)",
        [
            f"Distinction de périmètre : ENF ({fr(r25['taux_ces_entreprises_pct'], 1)} %) et Ménages ({fr(r25['taux_ces_menages_pct'], 1)} %) portent sur l'ensemble des établissements de crédit (EC = banques + sociétés de financement). Le taux global Banques ({fr(r25['taux_ces_global_pct'], 1)} %) exclut les sociétés de financement et inclut les crédits aux ASF et au secteur public (sinistralité ≈ 0 %).",
            f"En 2025, les provisions constituées atteignent {fr(r25['provisions_ces_mdh']/1000.0, 1)} MMDH (couverture globale de {fr(r25['taux_couverture_provisions_global_pct'], 0)} % ; ENF {fr(r25['taux_couverture_entreprises_pct'], 0)} %, ménages {fr(r25['taux_couverture_menages_pct'], 0)} %) et le risque net non provisionné ressort à {fr(r25['risque_net_non_provisionne_mdh']/1000.0, 1)} MMDH ({fr(r25['risque_net_pct_credit_total'], 2)} % du crédit total).",
        ],
        "Bank Al-Maghrib, Rapports annuels sur la supervision bancaire (DSB 2020–2025, base sociale).",
    )
    fig.subplots_adjust(top=0.905, bottom=0.125)
    save_editorial(fig, "E3_qualite_actifs_risque_net.png")


# ======================================================================
# E4 — Finance participative : montée en puissance et déficit de dépôts
# ======================================================================
def chart_e4() -> None:
    fp = pd.read_csv(DIR_1D / "03_finance_participative.csv")
    fp["dt"] = pd.to_datetime(fp["date"])
    fp["fin_mmdh"] = fp["financements_participatifs_total_mdh"] / 1000.0
    fp["mour_mmdh"] = fp["mourabaha_immobiliere_mdh"] / 1000.0
    fp["dep_mmdh"] = (fp["depots_a_vue_participatifs_mdh"] + fp["depots_investissement_mdh"]) / 1000.0

    last = fp.iloc[-1]
    gap = float(last["fin_mmdh"] - last["dep_mmdh"])
    ratio_fd = float(last["fin_mmdh"] / last["dep_mmdh"] * 100.0)
    part_immo_in_fp = float(last["mour_mmdh"] / last["fin_mmdh"] * 100.0)

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.6, 5.20), gridspec_kw={"width_ratios": [1.16, 0.94], "wspace": 0.26}
    )

    # Panneau A : Encours financements vs dépôts (zéro tick 2028)
    ax1.fill_between(fp["dt"], fp["dep_mmdh"], fp["fin_mmdh"], color=BRICK, alpha=0.075, zorder=1)
    ax1.plot(fp["dt"], fp["fin_mmdh"], color=NAVY, lw=2.4, zorder=4)
    ax1.plot(fp["dt"], fp["mour_mmdh"], color=TEAL, lw=2.1, zorder=3)
    ax1.plot(fp["dt"], fp["dep_mmdh"], color=SLATE, lw=1.9, ls="--", zorder=3)

    x_last = last["dt"]
    ax1.annotate(
        "", xy=(x_last, last["fin_mmdh"]), xytext=(x_last, last["dep_mmdh"]),
        arrowprops={"arrowstyle": "<->", "color": BRICK, "lw": 1.15},
    )
    ax1.text(
        pd.Timestamp("2026-08-15"), 26.8,
        f"Écart : {fr(gap, 1)} MMDH\nFin./Dép. : {fr(ratio_fd, 1)} %",
        ha="right", va="center", fontsize=7.6, color=BRICK, fontweight="bold",
        bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": "#FECACA", "lw": 0.75},
    )

    ax1.text(x_last + pd.Timedelta(days=52), last["fin_mmdh"], f"Financements totaux\n{fr(last['fin_mmdh'], 1)} MMDH",
             va="center", ha="left", fontsize=8.1, fontweight="bold", color=NAVY, linespacing=0.98)
    ax1.text(x_last + pd.Timedelta(days=52), last["mour_mmdh"], f"Mourabaha immo.\n{fr(last['mour_mmdh'], 1)} MMDH",
             va="center", ha="left", fontsize=8.0, fontweight="bold", color=TEAL, linespacing=0.98)
    ax1.text(x_last + pd.Timedelta(days=52), last["dep_mmdh"], f"Dépôts (DAV + inv.)\n{fr(last['dep_mmdh'], 1)} MMDH",
             va="center", ha="left", fontsize=8.0, color=SLATE, linespacing=0.98)

    ticks_fp = [pd.Timestamp(f"{y}-01-01") for y in [2020, 2022, 2024, 2026]]
    ax1.set_xlim(pd.Timestamp("2018-08-01"), pd.Timestamp("2029-11-01"))
    ax1.set_xticks(ticks_fp)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax1.set_ylim(0, 58)
    ax1.set_ylabel("Encours (MMDH)")
    ax1.set_title("A. Financements et dépôts participatifs (MMDH)", loc="left", pad=10)

    # Panneau B : Part de la Mourabaha immobilière dans le crédit immobilier total
    ax2.fill_between(fp["dt"], 0, fp["part_mourabaha_immo_pct"], color=TEAL, alpha=0.12)
    ax2.plot(fp["dt"], fp["part_mourabaha_immo_pct"], color=TEAL, lw=2.4)
    ax2.scatter([x_last], [last["part_mourabaha_immo_pct"]], color=TEAL, s=42, zorder=5, edgecolors="white", linewidth=0.85)

    ax2.text(
        x_last - pd.Timedelta(days=15), last["part_mourabaha_immo_pct"] + 0.72,
        f"{fr(last['part_mourabaha_immo_pct'], 1)} % (oct. 2026)",
        ha="right", va="bottom", fontsize=8.6, fontweight="bold", color=TEAL,
    )
    ax2.text(
        0.04, 0.93,
        f"La Mourabaha immobilière représente\n{fr(part_immo_in_fp, 1)} % des financements participatifs.\n"
        f"Encours déjà consolidés dans le crédit\nimmobilier total publié par BAM (T12).",
        transform=ax2.transAxes, ha="left", va="top", fontsize=7.9, color=SLATE,
        bbox={"boxstyle": "round,pad=0.32", "fc": BG_BAND, "ec": "none"},
    )

    ax2.set_xlim(pd.Timestamp("2018-08-01"), pd.Timestamp("2027-05-01"))
    ax2.set_xticks(ticks_fp)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.set_ylim(0, 14.2)
    ax2.set_ylabel("Part du crédit immobilier total (%)")
    ax2.set_title("B. Poids de la Mourabaha dans l'immobilier total", loc="left", pad=10)

    register_caption(
        "E4",
        "E4_finance_participative.png",
        "Développement de la finance participative et déficit structurel de dépôts",
        "Encours mensuels des banques et fenêtres participatives (oct. 2018 – oct. 2026, MMDH) et part dans le crédit immobilier total (%)",
        [
            f"À oct. 2026, les financements participatifs ({fr(last['fin_mmdh'], 1)} MMDH) dépassent les dépôts participatifs ({fr(last['dep_mmdh'], 1)} MMDH, DAV + investissement) de {fr(gap, 1)} MMDH, soit un ratio financements/dépôts de {fr(ratio_fd, 1)} %.",
            f"La Mourabaha immobilière ({fr(last['mour_mmdh'], 1)} MMDH) représente {fr(part_immo_in_fp, 1)} % des financements participatifs et {fr(last['part_mourabaha_immo_pct'], 1)} % du crédit immobilier total ; ces encours sont déjà consolidés dans la série immobilière totale publiée par BAM (T12).",
        ],
        "Bank Al-Maghrib (Statistiques monétaires, situation des banques et fenêtres participatives, oct. 2018 – oct. 2026).",
    )
    fig.subplots_adjust(top=0.905, bottom=0.125)
    save_editorial(fig, "E4_finance_participative.png")


# ======================================================================
# E5 — Déficit structurel de liquidité BAM et moteurs des AOR
# ======================================================================
def chart_e5() -> None:
    tm = pd.read_csv(DIR_CLEAN / "taux_marches.csv")
    tm["dt"] = pd.to_datetime(tm["date"])
    tm = tm[tm["dt"] >= "2008-01-01"].copy()

    mon = pd.read_csv(DIR_CLEAN / "monetaire_mensuel.csv")
    mon["dt"] = pd.to_datetime(mon["date"])
    mon = mon[mon["dt"] >= "2008-01-01"].copy()
    mon["cf_m3"] = mon["circulation_fiduciaire_mdh"] / mon["m3_mdh"] * 100.0

    falb = pd.read_csv(DIR_CLEAN / "falb_annuel.csv")
    f25 = falb[falb["annee"] == 2025].iloc[0]

    ext = pd.read_csv(DIR_1D / "05_aor_balance_ext_change.csv")
    ext_a = ext[ext["frequence"] == "annuel"].copy()
    ext_a["yr"] = pd.to_datetime(ext_a["date"]).dt.year
    ext_a = ext_a[ext_a["yr"] >= 2010].reset_index(drop=True)
    e25 = ext_a[ext_a["yr"] == 2025].iloc[0]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 5.25), gridspec_kw={"width_ratios": [1.08, 1.04], "wspace": 0.34}
    )

    # Panneau A : Barres douces arrière-plan (interventions BAM) + courbe nette premier plan (Cash/M3)
    interv = tm["interventions_bam_total_moy_mdh"] / 1000.0
    last_tm = tm.dropna(subset=["interventions_bam_total_moy_mdh"]).iloc[-1]
    last_cf = mon.dropna(subset=["cf_m3"]).iloc[-1]

    bar_cols = [NAVY if dt == last_tm["dt"] else "#CBD5E1" for dt in tm["dt"]]
    ax1.bar(tm["dt"], interv, width=29, color=bar_cols, alpha=0.86, edgecolor="none", zorder=1)
    ax1.set_ylim(0, 184)
    ax1.set_ylabel("Interventions BAM, moy. mens. (MMDH)", color=SLATE)
    ax1.tick_params(axis="y", labelcolor=SLATE)

    ticks_e5a = [pd.Timestamp(f"{y}-01-01") for y in [2008, 2011, 2014, 2017, 2020, 2023, 2026]]
    ax1.set_xticks(ticks_e5a)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.spines["left"].set_visible(False)
    ax1b.spines["right"].set_color(BRICK)
    ax1b.spines["right"].set_linewidth(0.75)
    ax1b.plot(mon["dt"], mon["cf_m3"], color=BRICK, lw=2.2, zorder=4)
    ax1b.scatter([last_cf["dt"]], [last_cf["cf_m3"]], color=BRICK, s=34, zorder=5, edgecolors="white", linewidth=0.7)
    ax1b.set_ylim(14, 29.0)
    ax1b.set_ylabel("Circulation fiduciaire / M3 (%)", color=BRICK)
    ax1b.tick_params(axis="y", labelcolor=BRICK)
    ax1b.grid(False)

    ax1.text(
        last_tm["dt"] + pd.Timedelta(days=110), last_tm["interventions_bam_total_moy_mdh"] / 1000.0 + 3.0,
        f"BAM (déc. 26)\n{fr(last_tm['interventions_bam_total_moy_mdh']/1000.0, 1)} MMDH",
        fontsize=7.8, fontweight="bold", color=NAVY, ha="left", va="center", linespacing=0.98,
    )
    ax1b.text(
        last_cf["dt"] + pd.Timedelta(days=130), last_cf["cf_m3"] - 1.5,
        f"Cash / M3\n{fr(last_cf['cf_m3'], 1)} %",
        fontsize=7.9, fontweight="bold", color=BRICK, ha="left", va="top", linespacing=0.98,
    )

    ax1.text(
        0.03, 0.95,
        f"Besoin moyen annuel (FALB 2025) :\n{fr(f25['besoin_liquidite_moy_mdh']/1000.0, 1)} MMDH",
        transform=ax1.transAxes, ha="left", va="top", fontsize=7.8, color=SLATE,
        bbox={"boxstyle": "round,pad=0.28", "fc": BG_BAND, "ec": "none"},
    )
    leg_e5a = [
        Patch(facecolor="#CBD5E1", label="Interventions BAM (barres, éch. g.)"),
        Line2D([0], [0], color=BRICK, lw=2.2, label="Cash / M3 (courbe, éch. dr.)"),
    ]
    ax1.legend(handles=leg_e5a, loc="upper left", bbox_to_anchor=(0.01, 0.78), fontsize=7.8)
    ax1.set_xlim(pd.Timestamp("2007-09-01"), pd.Timestamp("2031-03-01"))
    ax1.set_title("A. Refinancement BAM et poids du cash (2008–2026)", loc="left", pad=10)

    # Panneau B : AOR + Voyages + MRE (2010–2025)
    ax2.bar(ext_a["yr"], ext_a["aor_mmdh"], width=0.68, color=PALE, label="AOR (stock fin d'année)", zorder=1)
    ax2.plot(ext_a["yr"], ext_a["recettes_voyages_mmdh"], "-o", color=TEAL, lw=2.2, ms=4.0, label="Recettes voyages", zorder=4)
    ax2.plot(ext_a["yr"], ext_a["transferts_mre_mmdh"], "-s", color=NAVY, lw=2.1, ms=3.8, label="Transferts MRE", zorder=4)

    ax2.text(
        2025, e25["aor_mmdh"] + 11,
        f"{fr(e25['aor_mmdh'], 1)} MMDH\n({fr(e25['couverture_importations_mois'], 1)} mois imp.)",
        ha="right", va="bottom", fontsize=7.9, color=SLATE, fontweight="bold", linespacing=0.98,
    )
    ax2.text(
        2025.40, e25["recettes_voyages_mmdh"] + 8,
        f"Voyages\n{fr(e25['recettes_voyages_mmdh'], 1)}",
        ha="left", va="center", fontsize=8.0, fontweight="bold", color=TEAL, linespacing=0.98,
    )
    ax2.text(
        2025.40, e25["transferts_mre_mmdh"] - 14,
        f"MRE\n{fr(e25['transferts_mre_mmdh'], 1)}",
        ha="left", va="center", fontsize=8.0, fontweight="bold", color=NAVY, linespacing=0.98,
    )

    diff_vm = float(e25["recettes_voyages_mmdh"] - e25["transferts_mre_mmdh"])
    ax2.text(
        0.03, 0.95,
        f"Croisement 2025 :\nVoyages > MRE ({fr(diff_vm, 1, signed=True)} MMDH)",
        transform=ax2.transAxes, ha="left", va="top", fontsize=7.8, color=TEAL,
        bbox={"boxstyle": "round,pad=0.28", "fc": BG_BAND, "ec": "none"},
    )

    ax2.set_xlim(2009.3, 2028.7)
    ax2.set_ylim(0, 525)
    ax2.set_xticks([2010, 2013, 2016, 2019, 2022, 2025])
    ax2.set_ylabel("Milliards de dirhams (MMDH)")
    ax2.set_title("B. Réserves de change (AOR) et moteurs (2010–2025)", loc="left", pad=10)
    ax2.legend(loc="upper left", bbox_to_anchor=(0.01, 0.78), fontsize=7.8)

    register_caption(
        "E5",
        "E5_liquidite_bam_et_moteurs_aor.png",
        "Déficit structurel de liquidité bancaire et moteurs des réserves de change",
        "Interventions moyennes mensuelles de BAM (MMDH) et part du cash dans M3 (%) sur 2008–2026 ; AOR, recettes voyages et transferts MRE (MMDH, 2010–2025)",
        [
            f"Panneau A : derniers points observés — interventions BAM à {fr(last_tm['interventions_bam_total_moy_mdh']/1000.0, 1)} MMDH (déc. 2026, barre bleu marine) et circulation fiduciaire / M3 à {fr(last_cf['cf_m3'], 1)} % (oct. 2026). Besoin moyen annuel de liquidité FALB 2025 : {fr(f25['besoin_liquidite_moy_mdh']/1000.0, 1)} MMDH.",
            f"Panneau B : en 2025, les AOR atteignent {fr(e25['aor_mmdh'], 1)} MMDH ({fr(e25['couverture_importations_mois'], 1)} mois d'importations) et les recettes voyages ({fr(e25['recettes_voyages_mmdh'], 1)} MMDH) dépassent les transferts MRE ({fr(e25['transferts_mre_mmdh'], 1)} MMDH) de {fr(diff_vm, 1)} MMDH.",
        ],
        "Bank Al-Maghrib (Statistiques monétaires, marché monétaire, FALB) et Office des Changes (2010–2025).",
    )
    fig.subplots_adjust(top=0.905, bottom=0.125)
    save_editorial(fig, "E5_liquidite_bam_et_moteurs_aor.png")


# ======================================================================
# E6 — Épargne financière (DAV/DAT/OPCVM) et détenteurs de BDT 2025
# ======================================================================
def chart_e6() -> None:
    mon = pd.read_csv(DIR_CLEAN / "monetaire_mensuel.csv")
    mon["dt"] = pd.to_datetime(mon["date"])
    mon = mon[mon["dt"] >= "2002-01-01"].copy()
    mon["part_dav"] = mon["depots_dav_mdh"] / mon["depots_bancaires_total_mdh"] * 100.0
    mon["part_carnet"] = mon["depots_carnet_mdh"] / mon["depots_bancaires_total_mdh"] * 100.0
    mon["part_dat"] = mon["depots_dat_mdh"] / mon["depots_bancaires_total_mdh"] * 100.0
    mon["opcvm_m3"] = (mon["opcvm_monetaires_encours_mdh"] + mon["opcvm_obligations_encours_mdh"]) / mon["m3_mdh"] * 100.0

    t21 = pd.read_csv(TAB_DIR / "tab_21_detenteurs_bdt_1d.csv")
    b25 = t21[(t21["annee"] == 2025) & (t21["perimetre"] == "BAM_comptes_patrimoine")].iloc[0]
    d25 = t21[(t21["annee"] == 2025) & (t21["perimetre"] == "DTFE_BDT_adjudication")].iloc[0]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 5.25), gridspec_kw={"width_ratios": [1.10, 1.04], "wspace": 0.25}
    )

    # Panneau A : Traits pleins (% dépôts) vs trait tireté (% M3)
    ax1.plot(mon["dt"], mon["part_dav"], color=NAVY, lw=2.3, ls="-")
    ax1.plot(mon["dt"], mon["opcvm_m3"], color=TEAL, lw=2.1, ls="--")
    ax1.plot(mon["dt"], mon["part_carnet"], color=MUTED, lw=1.7, ls="-")
    ax1.plot(mon["dt"], mon["part_dat"], color=BRICK, lw=2.0, ls="-")

    l_dep = mon.dropna(subset=["part_dav"]).iloc[-1]
    l_opc = mon.dropna(subset=["opcvm_m3"]).iloc[-1]
    x_end = l_dep["dt"] + pd.Timedelta(days=130)

    ax1.text(x_end, l_dep["part_dav"], f"DAV : {fr(l_dep['part_dav'], 1)} %",
             va="center", ha="left", fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.text(x_end, l_opc["opcvm_m3"], f"OPCVM / M3\n{fr(l_opc['opcvm_m3'], 1)} % (tirets)",
             va="center", ha="left", fontsize=7.9, fontweight="bold", color=TEAL, linespacing=0.98)
    ax1.text(x_end, l_dep["part_carnet"] + 1.4, f"Carnet : {fr(l_dep['part_carnet'], 1)} %",
             va="center", ha="left", fontsize=7.9, color=SLATE)
    ax1.text(x_end, l_dep["part_dat"] - 1.2, f"DAT : {fr(l_dep['part_dat'], 1)} %",
             va="center", ha="left", fontsize=8.0, fontweight="bold", color=BRICK)

    ticks_e6 = [pd.Timestamp(f"{y}-01-01") for y in [2002, 2006, 2010, 2014, 2018, 2022, 2026]]
    ax1.set_xlim(pd.Timestamp("2001-09-01"), pd.Timestamp("2034-03-01"))
    ax1.set_xticks(ticks_e6)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax1.set_ylim(0, 82)
    ax1.set_ylabel("% des dépôts bancaires (ou % de M3)")
    ax1.set_title("A. Dépôts (% total) et OPCVM (% M3, tirets)", loc="left", pad=10)

    # Panneau B : Deux barres horizontales 100 % strictement séparées
    cats = [
        ("OPCVM", "part_opcvm_pct", TEAL, "white"),
        ("Banques", "part_banques_pct", NAVY, "white"),
        ("Ass., retraites & CDG", "part_ass_ret_pct", SLATE, "white"),
        ("Autres", "part_autres_pct", LIGHT, INK),
    ]

    for y_pos, row, heading in [
        (1.03, b25, f"Périmètre BAM — Comptes de patrimoine\n({fr(b25['encours_total_mmdh'], 1)} MMDH, val. marché OPCVM)"),
        (0.08, d25, f"Périmètre DTFE — BDT par adjudication\n({fr(d25['encours_total_mmdh'], 1)} MMDH, valeur nominale)"),
    ]:
        left = 0.0
        for _, col, color, txt_color in cats:
            w = float(row[col])
            ax2.barh(y_pos, w, left=left, height=0.38, color=color, edgecolor="white", linewidth=1.15)
            ax2.text(
                left + w / 2.0, y_pos, f"{fr(w, 1)} %",
                ha="center", va="center", fontsize=8.4, fontweight="bold", color=txt_color,
            )
            left += w
        ax2.text(0.0, y_pos + 0.225, heading, ha="left", va="bottom", fontsize=8.2, fontweight="bold", color=INK, linespacing=1.15)

    ax2.axhline(0.57, color=MUTED, ls="--", lw=0.95)
    ax2.text(
        50, 0.59,
        "Périmètres distincts — ne pas comparer niveau à niveau",
        ha="center", va="bottom", fontsize=7.6, style="italic", color=SLATE,
        bbox={"boxstyle": "round,pad=0.18", "fc": "white", "ec": "none"},
    )

    ax2.set_xlim(0, 100)
    ax2.set_ylim(-0.36, 1.56)
    ax2.set_yticks([])
    ax2.set_xlabel("Part de l'encours (%)")
    ax2.spines["left"].set_visible(False)
    ax2.grid(False)
    ax2.set_title("B. Détenteurs de la dette intérieure en 2025", loc="left", pad=10)

    leg_handles = [Patch(facecolor=c, label=l) for l, _, c, _ in cats]
    ax2.legend(handles=leg_handles, loc="lower center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=8.0)

    register_caption(
        "E6",
        "E6_epargne_opcvm_et_detenteurs_bdt.png",
        "Redistribution de l'épargne financière et détenteurs de la dette intérieure",
        "Composition des dépôts bancaires (% du total) et OPCVM mon./oblig. (% de M3) sur 2002–oct. 2026 ; détention de la dette intérieure en 2025 (%)",
        [
            "Dénominateurs distincts dans le panneau A : DAV, comptes sur carnet et DAT (traits pleins) sont rapportés au total des dépôts bancaires ; OPCVM monétaires et obligataires (tirets) sont rapportés à M3.",
            "Les deux mois non publiés pour l'encours OPCVM obligataires (juil. et août 2026) sont laissés vierges sans aucune interpolation.",
            f"Les deux périmètres de détention 2025 du panneau B ne sont pas comparables niveau à niveau : BAM comptes de patrimoine ({fr(b25['encours_total_mmdh'], 1)} MMDH, valorisation de marché pour les OPCVM : OPCVM {fr(b25['part_opcvm_pct'], 1)} % > Banques {fr(b25['part_banques_pct'], 1)} %) vs DTFE BDT par adjudication ({fr(d25['encours_total_mmdh'], 1)} MMDH, valeur nominale : Banques {fr(d25['part_banques_pct'], 1)} % > OPCVM {fr(d25['part_opcvm_pct'], 1)} %).",
        ],
        "Bank Al-Maghrib (Statistiques monétaires ; Rapport annuel 2025) et MEF/DTFE (Rapport sur la dette publique 2025).",
    )
    fig.subplots_adjust(top=0.905, bottom=0.125)
    save_editorial(fig, "E6_epargne_opcvm_et_detenteurs_bdt.png")


# ======================================================================
# E7 — Politique monétaire, taux directeur réel et courbe BDT
# ======================================================================
def chart_e7() -> None:
    scm = pd.read_csv(TAB_DIR / "series_composites_mensuel_1b.csv")
    scm["dt"] = pd.to_datetime(scm["date"])
    scm = scm[scm["dt"] >= "2018-01-01"].copy()

    tm = pd.read_csv(DIR_CLEAN / "taux_marches.csv")
    tm["dt"] = pd.to_datetime(tm["date"])
    tm = tm[tm["dt"] >= "2018-01-01"].copy()

    last_tm = tm.dropna(subset=["bdt_10a_pct", "bdt_52s_pct"]).iloc[-1]
    last_real = scm.dropna(subset=["td_reel_pct"]).iloc[-1]
    pente_pb = (float(last_tm["bdt_10a_pct"]) - float(last_tm["bdt_52s_pct"])) * 100.0

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.8, 5.25), gridspec_kw={"width_ratios": [1.06, 1.06], "wspace": 0.27}
    )

    ticks_e7 = [pd.Timestamp(f"{y}-01-01") for y in [2018, 2020, 2022, 2024, 2026]]

    # Panneau A : Corridor regroupé + TD réel ex-post (zéro tick 2028)
    ax1.axhline(0, color=SLATE, lw=0.75, zorder=1)
    td_r = scm["td_reel_pct"]
    ax1.fill_between(scm["dt"], td_r, 0, where=(td_r < 0), interpolate=True, color=BRICK, alpha=0.11, zorder=1)
    ax1.step(tm["dt"], tm["taux_directeur_long_pct"], where="post", color=NAVY, lw=2.3, zorder=4)
    ax1.plot(tm["dt"], tm["tmp_interbancaire_moy_pct"], color=SLATE, lw=1.0, alpha=0.85, zorder=3)
    ax1.plot(tm["dt"], tm["monia_moy_pct"], color=TEAL, lw=1.4, ls=":", zorder=4)
    ax1.plot(scm["dt"], td_r, color=BRICK, lw=2.0, zorder=5)
    ax1.scatter([last_real["dt"]], [last_real["td_reel_pct"]], color=BRICK, s=36, zorder=6, edgecolors="white", linewidth=0.75)

    x_tm = last_tm["dt"] + pd.Timedelta(days=80)
    ax1.text(
        x_tm, float(last_tm["taux_directeur_long_pct"]),
        f"TD / TMP : {fr(last_tm['taux_directeur_long_pct'], 2)} %\nMONIA : {fr(last_tm['monia_moy_pct'], 2)} %",
        va="center", ha="left", fontsize=7.9, fontweight="bold", color=NAVY, linespacing=1.18,
    )
    ax1.text(
        last_real["dt"] + pd.Timedelta(days=95), float(last_real["td_reel_pct"]) - 0.15,
        f"TD réel\n{fr(last_real['td_reel_pct'], 2)} %\n(nov. 2026)",
        va="top", ha="left", fontsize=8.0, color=BRICK, fontweight="bold", linespacing=1.02,
    )
    ax1.text(
        pd.Timestamp("2023-08-15"), -7.1,
        "Épisode d'inflation importée\n(TD réel < −7 % début 2023)",
        ha="left", va="bottom", fontsize=7.6, color=BRICK,
    )

    ax1.set_xlim(pd.Timestamp("2017-10-01"), pd.Timestamp("2030-06-01"))
    ax1.set_xticks(ticks_e7)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax1.set_ylim(-8.0, 4.2)
    ax1.set_ylabel("Taux d'intérêt (%)")
    ax1.set_title("A. Corridor monétaire et TD réel ex-post", loc="left", pad=10)

    # Panneau B : Courbe secondaire BDT & pentification (zéro tick 2028)
    ax2.fill_between(tm["dt"], tm["bdt_52s_pct"], tm["bdt_10a_pct"], color=BG_BAND, alpha=0.92, zorder=1)
    ax2.plot(tm["dt"], tm["bdt_10a_pct"], color=BRICK, lw=2.3, zorder=4)
    ax2.plot(tm["dt"], tm["bdt_5a_pct"], color=MUTED, lw=1.5, zorder=3)
    ax2.plot(tm["dt"], tm["bdt_52s_pct"], color=NAVY, lw=2.1, zorder=4)

    ax2.text(x_tm, float(last_tm["bdt_10a_pct"]), f"BDT 10A\n{fr(last_tm['bdt_10a_pct'], 2)} %",
             va="center", ha="left", fontsize=8.1, fontweight="bold", color=BRICK, linespacing=1.0)
    ax2.text(x_tm, float(last_tm["bdt_5a_pct"]), f"BDT 5A\n{fr(last_tm['bdt_5a_pct'], 2)} %",
             va="center", ha="left", fontsize=7.9, color=SLATE, linespacing=1.0)
    ax2.text(x_tm, float(last_tm["bdt_52s_pct"]), f"BDT 52s\n{fr(last_tm['bdt_52s_pct'], 2)} %",
             va="center", ha="left", fontsize=8.1, fontweight="bold", color=NAVY, linespacing=1.0)

    ax2.text(
        0.04, 0.94,
        f"Déc. 2026 — Pente 10A − 52s :\n{fr(pente_pb, 0, signed=True)} pb",
        transform=ax2.transAxes, ha="left", va="top", fontsize=8.2, fontweight="bold", color=INK,
        bbox={"boxstyle": "round,pad=0.30", "fc": BG_BAND, "ec": LIGHT, "lw": 0.65},
    )

    ax2.set_xlim(pd.Timestamp("2017-10-01"), pd.Timestamp("2029-05-01"))
    ax2.set_xticks(ticks_e7)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.set_ylim(1.2, 4.9)
    ax2.set_ylabel("Rendement secondaire (%)")
    ax2.set_title("B. Rendements secondaires BDT (2018–déc. 2026)", loc="left", pad=10)

    register_caption(
        "E7",
        "E7_taux_directeur_reel_et_courbe_bdt.png",
        "Politique monétaire, taux directeur réel et pentification de la courbe BDT",
        "Corridor monétaire (TD, TMP, MONIA) et taux directeur réel ex-post (2018–2026, %) ; rendements secondaires souverains 52s, 5A et 10A (2018–déc. 2026, %)",
        [
            f"Le taux directeur réel ex-post est défini comme TD moins IPC en glissement annuel (dernier IPC disponible : nov. 2026, TD réel = {fr(last_real['td_reel_pct'], 2)} %).",
            f"Sur l'échelle −8 % à +4 %, TD, TMP ({fr(last_tm['taux_directeur_long_pct'], 2)} %) et MONIA ({fr(last_tm['monia_moy_pct'], 2)} %) se confondent visuellement et sont regroupés dans une annotation unique.",
            f"À fin déc. 2026, la courbe secondaire se pentifie à {fr(pente_pb, 0, signed=True)} pb sur le segment 10A − 52s ({fr(last_tm['bdt_10a_pct'], 2)} % vs {fr(last_tm['bdt_52s_pct'], 2)} %).",
        ],
        "Bank Al-Maghrib (marché monétaire, courbe secondaire BDT) et HCP (IPC).",
    )
    fig.subplots_adjust(top=0.905, bottom=0.125)
    save_editorial(fig, "E7_taux_directeur_reel_et_courbe_bdt.png")


# ======================================================================
# E8 — Différentiel de transmission actif / passif (+100 pb de TD)
# ======================================================================
def chart_e8() -> None:
    t16 = pd.read_csv(TAB_DIR / "tab_16_passthrough_dynamique.csv")
    mon = pd.read_csv(DIR_CLEAN / "monetaire_mensuel.csv").dropna(subset=["depots_bancaires_total_mdh"])
    m_last = mon.iloc[-1]
    dav_pct = float(m_last["depots_dav_mdh"] / m_last["depots_bancaires_total_mdh"] * 100.0)
    dat_pct = float(m_last["depots_dat_mdh"] / m_last["depots_bancaires_total_mdh"] * 100.0)

    labels_map = {
        "deb_tresorerie": "Crédits de trésorerie (T+3)",
        "deb_global": "Taux débiteur global (T+3)",
        "deb_tpme": "TPME (T+3)",
        "deb_equipement": "Crédits d'équipement (T+3)",
        "deb_particuliers": "Particuliers (T+3)",
        "deb_conso": "Crédits à la consommation (T+3)",
        "deb_immobilier": "Crédits immobiliers (T+3)",
        "dat_6m": "DAT 6 mois (M+6)",
        "dat_12m": "DAT 12 mois (M+6)",
    }

    actif = t16[
        (t16["etape"] == "E2_trimestriel_F4_m2018")
        & (t16["modele"] == "symetrique_DL0_3")
        & (t16["horizon_label"] == "T+3")
    ].copy().sort_values("cumul_pb_pour_100pb", ascending=False)

    passif = t16[
        (t16["etape"] == "E2_mensuel_DAT")
        & (t16["modele"] == "symetrique_DL0_6")
        & (t16["horizon_label"] == "M+6")
    ].copy().sort_values("cumul_pb_pour_100pb", ascending=False)

    rows = []
    y_cursor = len(actif) + len(passif) + 0.7
    for _, r in actif.iterrows():
        rows.append((y_cursor, r, "actif"))
        y_cursor -= 1.0
    sep_y = y_cursor + 0.12
    y_cursor -= 0.75
    for _, r in passif.iterrows():
        rows.append((y_cursor, r, "passif"))
        y_cursor -= 1.0

    fig, ax = plt.subplots(figsize=(10.6, 5.15))
    ax.axvline(100, color=MUTED, ls="--", lw=1.05, zorder=1)
    ax.text(100, rows[0][0] + 0.62, "Transmission intégrale (+100 pb)", ha="center", va="bottom",
            fontsize=8.0, color=SLATE, style="italic")

    ax.axhline(sep_y, color=LIGHT, ls="--", lw=0.95, zorder=1)
    ax.text(2.0, sep_y + 0.14, "PASSIF RÉMUNÉRÉ (M+6)", fontsize=7.6, fontweight="bold", color=BRICK, va="bottom", ha="left")
    ax.text(2.0, rows[0][0] + 0.56, "ACTIF — TAUX DÉBITEURS (T+3)", fontsize=7.6, fontweight="bold", color=NAVY, va="bottom", ha="left")

    yticks, ylabels = [], []
    cap_h = 0.13
    for yp, r, grp in rows:
        est = float(r["cumul_pb_pour_100pb"])
        lo = float(r["ci90_low_pb"])
        hi = float(r["ci90_high_pb"])
        is_glob = r["variable_dep"] == "deb_global"
        col = BRICK if grp == "passif" else (TEAL if is_glob else NAVY)
        ax.barh(yp, est, height=0.60, color=col, alpha=0.91, zorder=3)

        # Moustache IC 90 % bicolore : blanche à l'intérieur de la barre, ardoise foncée à l'extérieur
        ax.plot([lo, est], [yp, yp], color="white", lw=1.55, alpha=0.96, zorder=4)
        ax.plot([lo, lo], [yp - cap_h, yp + cap_h], color="white", lw=1.55, alpha=0.96, zorder=4)
        ax.plot([est, hi], [yp, yp], color="#334155", lw=1.55, zorder=4)
        ax.plot([hi, hi], [yp - cap_h, yp + cap_h], color="#334155", lw=1.55, zorder=4)

        ax.text(
            max(est, hi) + 2.8, yp, f"+{fr(est, 0)} pb",
            va="center", ha="left", fontsize=8.8, fontweight="bold", color=col,
            bbox={"boxstyle": "round,pad=0.10", "fc": "white", "ec": "none", "alpha": 0.94}, zorder=5,
        )
        yticks.append(yp)
        ylabels.append(labels_map[r["variable_dep"]])

    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels, fontsize=9.0)
    for tick_lbl, (_, r, _) in zip(ax.get_yticklabels(), rows):
        if r["variable_dep"] == "deb_global":
            tick_lbl.set_fontweight("bold")
            tick_lbl.set_color(TEAL)
        elif r["variable_dep"] in ("dat_6m", "dat_12m"):
            tick_lbl.set_color(BRICK)

    ax.set_xlim(0, 142)
    ax.set_ylim(rows[-1][0] - 0.78, rows[0][0] + 1.12)
    ax.set_xlabel("Pass-through cumulé pour +100 pb de taux directeur (points de base, IC à 90 %)")
    style_barh_ax(ax)

    ax.text(
        0.99, 0.035,
        f"Structure du passif (oct. 2026) :\n"
        f"les dépôts à vue non rémunérés représentent\n"
        f"{fr(dav_pct, 1)} % des dépôts bancaires (DAT : {fr(dat_pct, 1)} %),\n"
        f"ce qui amortit la transmission au coût\n"
        f"moyen de la ressource.",
        transform=ax.transAxes, ha="right", va="bottom",
        fontsize=8.0, color=SLATE,
        bbox={"boxstyle": "round,pad=0.36", "fc": BG_BAND, "ec": LIGHT, "lw": 0.7},
    )

    register_caption(
        "E8",
        "E8_transmission_taux_actif_passif.png",
        "Différentiel de transmission d'une variation de +100 pb du taux directeur",
        "Pass-through cumulé (points de base, IC à 90 % HAC Newey-West) : taux débiteurs à T+3 vs dépôts à terme rémunérés à M+6",
        [
            "Échantillons d'estimation : taux débiteurs sur la base homogène m2018 (2018-T2 à 2026-T3, n = 33, indicatif car n < 35) ; DAT en fréquence mensuelle (2013 à 2026, n = 158).",
            f"À oct. 2026, les dépôts à vue non rémunérés représentent {fr(dav_pct, 1)} % des dépôts bancaires (DAT : {fr(dat_pct, 1)} %), ce qui amortit fortement la transmission au coût moyen de la ressource.",
            "Les segments blancs (à l'intérieur des barres) et gris ardoise (à l'extérieur) représentent la même barre d'erreur IC à 90 %.",
        ],
        "Estimations propres sur données Bank Al-Maghrib (modèles DL, écarts-types HAC Newey-West, tab_16).",
    )
    fig.subplots_adjust(top=0.915, bottom=0.125)
    save_editorial(fig, "E8_transmission_taux_actif_passif.png")


# ======================================================================
# E9 — Scénarios 2026–2028 (4 échelles propres) et chantiers 2026–2030
# ======================================================================
def chart_e9() -> None:
    t13 = pd.read_csv(TAB_DIR / "tab_13_synthese_cyclique_scenarios.csv")
    sc = t13[t13["bloc"] == "scenarios_2026_2028"].copy()
    piv = sc.pivot_table(index=["variable", "annee"], columns="scenario", values="valeur", aggfunc="first")

    ch = pd.read_csv(DIR_1D / "08_calendrier_chantiers_2026_2030.csv")
    ch_cost = ch.dropna(subset=["enveloppe_totale_mmdh"]).copy()

    eep_row = ch_cost[ch_cost["programme"].str.contains("EEP", case=False)].iloc[0]
    sec_rows = ch_cost[~ch_cost["programme"].str.contains("EEP", case=False)].copy()
    sec_rows = sec_rows.sort_values("enveloppe_totale_mmdh", ascending=True).reset_index(drop=True)

    fig = plt.figure(figsize=(12.2, 5.65))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.05, 1.15], wspace=0.40,
                  left=0.04, right=0.97, top=0.835, bottom=0.105)

    # Colonne A : 4 bandes empilées à échelles horizontales propres
    gs_a = gs[0].subgridspec(4, 1, hspace=1.08)

    vars_spec = [
        ("pib_non_agricole_croiss_pct", "PIB non agricole (croiss. %)", 1, (2.0, 5.8), [2, 3, 4, 5]),
        ("credit_snf_croiss_pct", "Crédit SNF hors ASF (croiss. %)", 1, (3.5, 11.2), [4, 6, 8, 10]),
        ("taux_directeur_eop_pct", "Taux directeur fin d'année (%)", 2, (1.80, 3.00), [2.00, 2.25, 2.50, 2.75]),
        ("taux_ces_pct", "Taux de CES (% crédit total)", 1, (6.6, 9.7), [7.0, 7.5, 8.0, 8.5, 9.0, 9.5]),
    ]

    for idx, (var, title_var, dec, xlim, xticks) in enumerate(vars_spec):
        ax = fig.add_subplot(gs_a[idx])
        c26 = float(piv.loc[(var, 2026), "Central"])
        c27 = float(piv.loc[(var, 2027), "Central"])
        c28 = float(piv.loc[(var, 2028), "Central"])
        b28 = float(piv.loc[(var, 2028), "Baissier"])
        h28 = float(piv.loc[(var, 2028), "Haussier"])

        lo, hi = min(b28, h28), max(b28, h28)
        ax.plot([lo, hi], [0, 0], color=LIGHT, lw=5.0, solid_capstyle="round", zorder=1)
        ax.scatter([c26], [0], marker="s", s=54, facecolor="white", edgecolor=SLATE, linewidth=1.5, zorder=3)
        ax.scatter([b28], [0], marker="o", s=68, color=BRICK, zorder=4, edgecolors="white", linewidth=0.8)
        ax.scatter([h28], [0], marker="o", s=68, color=TEAL, zorder=4, edgecolors="white", linewidth=0.8)
        ax.scatter([c28], [0], marker="D", s=72, color=NAVY, zorder=5, edgecolors="white", linewidth=0.9)

        # Étiquettes propres sur chaque échelle dédiée
        if var == "pib_non_agricole_croiss_pct":
            ax.text(c26, 0.30, f"{fr(c26, dec)} (2026)", ha="center", va="bottom", fontsize=7.6, color=SLATE)
            ax.text(b28, -0.28, fr(b28, dec), ha="center", va="top", fontsize=8.1, fontweight="bold", color=BRICK)
            ax.text(c28, 0.30, fr(c28, dec), ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=NAVY)
            ax.text(h28 + 0.08, 0.0, fr(h28, dec), ha="left", va="center", fontsize=8.2, fontweight="bold", color=TEAL)
        elif var == "credit_snf_croiss_pct":
            ax.text(b28 - 0.14, 0.0, fr(b28, dec), ha="right", va="center", fontsize=8.2, fontweight="bold", color=BRICK)
            ax.text(c28, 0.30, fr(c28, dec), ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=NAVY)
            ax.text(h28, 0.30, fr(h28, dec), ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=TEAL)
            ax.text(c26, 0.30, f"{fr(c26, dec)} (2026)", ha="center", va="bottom", fontsize=7.6, color=SLATE)
        elif var == "taux_directeur_eop_pct":
            ax.text(h28 - 0.03, 0.0, fr(h28, dec), ha="right", va="center", fontsize=8.2, fontweight="bold", color=TEAL)
            ax.text(c28, 0.30, f"{fr(c28, dec)} (2026 & 2028)", ha="center", va="bottom", fontsize=7.9, fontweight="bold", color=NAVY)
            ax.text(b28 + 0.03, 0.0, fr(b28, dec), ha="left", va="center", fontsize=8.2, fontweight="bold", color=BRICK)
        else:  # taux_ces_pct
            ax.text(h28 - 0.05, 0.0, fr(h28, dec), ha="right", va="center", fontsize=8.2, fontweight="bold", color=TEAL)
            ax.text(c28, 0.30, fr(c28, dec), ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=NAVY)
            ax.text(c26, -0.28, f"{fr(c26, dec)} (2026)", ha="center", va="top", fontsize=7.6, color=SLATE)
            ax.text(b28 + 0.05, 0.0, fr(b28, dec), ha="left", va="center", fontsize=8.2, fontweight="bold", color=BRICK)

        ax.set_xlim(*xlim)
        ax.set_ylim(-0.62, 0.72)
        ax.set_yticks([])
        ax.set_xticks(xticks)
        ax.set_xticklabels([fr(t, 2 if var == "taux_directeur_eop_pct" else (1 if var == "taux_ces_pct" else 0)) for t in xticks], fontsize=7.9)
        ax.spines["left"].set_visible(False)
        ax.grid(True, axis="x", color=GRID, lw=0.6, alpha=0.85)
        ax.grid(False, axis="y")
        ax.tick_params(axis="x", length=2.5, pad=2)

        # Titre gauche (variable) + trajectoire Central alignée à droite
        ax.text(0.0, 1.09, title_var, transform=ax.transAxes, ha="left", va="bottom",
                fontsize=8.6, fontweight="bold", color=INK)
        ax.text(1.0, 1.09, f"Central : {fr(c26, dec)} → {fr(c27, dec)} → {fr(c28, dec)} %",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=7.6, color=SLATE)

    # Titre & légende 1 ligne au-dessus de la colonne A
    fig.text(0.04, 0.968, "A. Fourchettes 2028 des trois scénarios (échelles propres, %)",
             fontsize=10.5, fontweight="bold", color=INK, ha="left", va="top")
    leg_a = [
        Line2D([0], [0], marker="s", color="none", markerfacecolor="white", markeredgecolor=SLATE, markeredgewidth=1.4, markersize=6.2, label="2026 Central"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=BRICK, markersize=6.8, label="2028 Baissier"),
        Line2D([0], [0], marker="D", color="none", markerfacecolor=NAVY, markersize=6.4, label="2028 Central"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=TEAL, markersize=6.8, label="2028 Haussier"),
    ]
    fig.legend(handles=leg_a, loc="upper left", bbox_to_anchor=(0.033, 0.930), ncol=4, fontsize=7.7, columnspacing=0.95, handletextpad=0.35)

    # Colonne B : Enveloppes de chantiers chiffrées (référence macro EEP isolée)
    ax2 = fig.add_subplot(gs[1])

    def short_prog(name: str, h1: int, h2: int) -> str:
        s = f"{str(h1)}–{str(h2)[-2:]}"
        if "hydrogène" in name.lower():
            return f"Hydrogène vert ({s})"
        if "PNAEPI" in name:
            return f"PNAEPI Eau ({s})"
        if "LGV" in name:
            return f"Rail & LGV ONCF ({s})"
        if "ONEE" in name:
            return f"Plan ONEE ({s})"
        if "aéroportuaire" in name.lower():
            return f"Aéroports ONDA ({s})"
        if "RER" in name:
            return f"RER & mod. rail ({s})"
        if "Dakhla" in name:
            return f"Port Dakhla Atl. ({s})"
        if "stades" in name.lower():
            return f"Stades ph. 1 ({s})"
        return f"{name[:24]} ({s})"

    ys_sec = np.arange(len(sec_rows))
    y_eep = len(sec_rows) + 1.05
    colors_sec = [TEAL if ("hydrogène" in p.lower() or "PNAEPI" in p or "ONEE" in p) else NAVY for p in sec_rows["programme"]]

    ax2.barh(ys_sec, sec_rows["enveloppe_totale_mmdh"], height=0.60, color=colors_sec, alpha=0.90)
    for i, r in sec_rows.iterrows():
        v = float(r["enveloppe_totale_mmdh"])
        ax2.text(v + 8.0, i, f"{fr(v, 1)} MMDH", va="center", ha="left", fontsize=8.3, color=INK, fontweight="bold")

    v_eep = float(eep_row["enveloppe_totale_mmdh"])
    ax2.barh(y_eep, v_eep, height=0.60, color=PALE, edgecolor=NAVY, linewidth=1.15, hatch="///")
    ax2.text(v_eep + 8.0, y_eep, f"{fr(v_eep, 1)} MMDH", va="center", ha="left", fontsize=8.5, color=NAVY, fontweight="bold")

    sep_b = len(sec_rows) + 0.12
    ax2.axhline(sep_b, color=MUTED, ls="--", lw=0.95)
    ax2.text(5.0, sep_b - 0.17, "Programmes sectoriels individuels (non cumulés avec le total EEP)",
             ha="left", va="top", fontsize=7.4, style="italic", color=SLATE)
    ax2.text(5.0, y_eep + 0.41, "Référence macroéconomique globale (ne pas sommer)",
             ha="left", va="bottom", fontsize=7.4, style="italic", color=NAVY)

    all_y = list(ys_sec) + [y_eep]
    all_lbl = [short_prog(r["programme"], int(r["horizon_debut"]), int(r["horizon_fin"])) for _, r in sec_rows.iterrows()]
    all_lbl.append("Invest. cumulés EEP (2026–28)")

    ax2.set_yticks(all_y)
    ax2.set_yticklabels(all_lbl, fontsize=8.6)
    ax2.get_yticklabels()[-1].set_fontweight("bold")
    ax2.get_yticklabels()[-1].set_color(NAVY)
    ax2.set_xlim(0, 650)
    ax2.set_ylim(-0.65, y_eep + 0.88)
    ax2.set_xlabel("Enveloppe publiée (MMDH)")
    ax2.set_title("B. Grandes enveloppes de chantiers 2026–2030", loc="left", pad=24)
    style_barh_ax(ax2)

    leg_b = [
        Patch(facecolor=TEAL, label="Eau / Énergie"),
        Patch(facecolor=NAVY, label="Transport / Ports / Stades"),
    ]
    ax2.legend(handles=leg_b, loc="lower right", bbox_to_anchor=(0.99, 0.02), fontsize=7.9)

    register_caption(
        "E9",
        "E9_scenarios_2026_2028_et_chantiers.png",
        "Scénarios macro-bancaires 2026–2028 et enveloppes de grands chantiers 2026–2030",
        "Fourchettes à horizon 2028 par scénario sur échelles propres (%) et principaux programmes d'investissement publics/PPP chiffrés (MMDH, non cumulés)",
        [
            "Panneau A : les quatre variables disposent chacune d'une échelle horizontale dédiée ; la trajectoire complète 2026 → 2027 → 2028 du scénario Central figure au-dessus à droite de chaque bande. La variable de crédit porte sur le crédit au secteur non financier (SNF + ménages, hors ASF).",
            f"Panneau B — non-additivité : la référence macroéconomique globale des investissements cumulés des EEP 2026–2028 ({fr(v_eep, 1)} MMDH, barre hachurée) ne doit jamais être additionnée aux programmes sectoriels individuels (risque de double comptage).",
            "Programmes majeurs sans enveloppe globale publiée (non tracés) : Grand Stade Hassan II de Benslimane, complexe portuaire Nador West Med (périmètre global) et réseau de zones logistiques (750 ha).",
        ],
        "Scénarios propres ancrés sur BAM (RPM T4 2026), HCP (BEE 2027) et MEF (PLF 2027) ; chantiers MEF/PLF, ONCF, ONDA et ONEE.",
    )
    save_editorial(fig, "E9_scenarios_2026_2028_et_chantiers.png")


def main() -> None:
    print("=== Sprint 1E — Génération des graphiques éditoriaux épurés E1–E9 (300 DPI) ===")
    CAPTIONS.clear()
    chart_e1()
    chart_e2()
    chart_e3()
    chart_e4()
    chart_e5()
    chart_e6()
    chart_e7()
    chart_e8()
    chart_e9()
    write_captions_md()
    print(f"=== Terminé : 9 PNG épurés + captions_editorial_p1.md dans {OUT_DIR.relative_to(ROOT)} ===")


if __name__ == "__main__":
    main()
