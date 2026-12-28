"""
11_charts_1c.py
Génération des 4 graphiques haute résolution (300 DPI) pour le Sprint 1C (Passe 1)
dans 04_outputs/partie1_macro/figures/ :
  - G10_elasticite_credit_cycle.png
  - G11_passthrough_dynamique.png
  - G12_ces_sensibilite_decomposition.png
  - G13_liquidite_eviction_granger.png

RÈGLE ABSOLUE :
  - Lecture seule stricte sur 02_clean/partie1_macro/
  - Toutes les valeurs tracées proviennent exclusivement des tables CSV du Sprint 1C
    (tab_15, tab_15b, tab_16, tab_17) produites par 10_econometrics_1c.py.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
TAB_DIR = ROOT / "04_outputs" / "partie1_macro" / "tables"
FIG_DIR = ROOT / "04_outputs" / "partie1_macro" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Palette éditoriale sobre (cohérente avec 09_charts_1b.py)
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
    "axes.titlesize": 11.2,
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
    "legend.fontsize": 8.2,
    "figure.facecolor": "white",
})


def add_footer(fig: plt.Figure, text: str) -> None:
    fig.text(0.015, 0.008, text, fontsize=7.5, color="#475569", ha="left", va="bottom", style="italic")


def save_fig(fig: plt.Figure, name: str) -> None:
    p = FIG_DIR / name
    fig.savefig(p, dpi=300, bbox_inches="tight", pad_inches=0.20, facecolor="white")
    plt.close(fig)
    print(f"[OK] {name} ({p.stat().st_size:,} B)")


def chart_g10(t15: pd.DataFrame) -> None:
    """Forest plot élasticités cumulées E1 : F3 trimestriel vs F2 annuel (avec/sans Covid)."""
    q_order = [
        ("d4_ln_credit_snf_hors_asf_pct", "d4_ln_va_non_agricole_vol_pct", "SNF hors ASF ~ VA non agri."),
        ("d4_ln_credit_snf_privees_pct", "d4_ln_va_non_agricole_vol_pct", "SNF privées ~ VA non agri."),
        ("d4_ln_credit_equipement_pct", "d4_ln_fbc_vol_pct", "Équipement ~ FBC vol. CVS"),
        ("d4_ln_credit_menages_pct", "d4_ln_rnbd_nominal_pct", "Ménages ~ RNBD nom."),
        ("d4_ln_credit_menages_pct", "d4_ln_va_non_agricole_vol_pct", "Ménages ~ VA non agri."),
    ]
    a_order = [
        ("d1_ln_credit_snf_hors_asf_pct", "pib_reel_wdi", "SNF hors ASF\n~ PIB réel (02–25)*"),
        ("d1_ln_credit_snf_privees_pct", "pib_reel_wdi", "SNF privées\n~ PIB réel (02–25)*"),
        ("d1_ln_credit_equipement_pct", "fbcf_nominal_retropole", "Équipement\n~ FBCF nom. (08–25)*"),
    ]

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(14.0, 5.8), gridspec_kw={"width_ratios": [1.12, 1.0], "wspace": 0.56}
    )

    def plot_panel(ax, df_bloc, specs, title, df_offset, xlim):
        y_pos = np.arange(len(specs))[::-1]
        for idx, (yd, xd, lbl) in enumerate(specs):
            yc = y_pos[idx]
            for variant, dy, color, marker, vlabel in [
                ("avec_Covid", +0.16, NAVY, "o", "Avec dummy Covid"),
                ("sans_Covid", -0.16, AMBER, "s", "Sans dummy Covid"),
            ]:
                sub = df_bloc[(df_bloc["variable_dep"] == yd) & (df_bloc["variable_exp"] == xd) & (df_bloc["variante"] == variant)]
                row = sub.iloc[0]
                est = float(row["cumul_sum_beta"])
                se = float(row["cumul_se_hac"])
                n = int(row["n"])
                df_resid = max(n - df_offset - (1 if variant == "avec_Covid" else 0), 5)
                t90 = stats.t.ppf(0.95, df_resid)
                t95 = stats.t.ppf(0.975, df_resid)
                yy = yc + dy
                ax.plot([est - t95 * se, est + t95 * se], [yy, yy], color=color, lw=1.4, alpha=0.55)
                ax.plot([est - t90 * se, est + t90 * se], [yy, yy], color=color, lw=3.0, alpha=0.9)
                ax.scatter([est], [yy], color=color, marker=marker, s=46, zorder=4,
                           label=vlabel if idx == 0 else None)
                # Toujours à droite de l'IC95 pour éviter toute collision avec l'axe Y
                tx = est + t95 * se + (xlim[1] - xlim[0]) * 0.022
                ax.text(tx, yy, f"{est:+.2f} (p={row['cumul_pval']:.2f})", va="center", ha="left", fontsize=7.2, color=color)

        ax.axvline(0.0, color=CRIMSON, ls="--", lw=1.0, alpha=0.85)
        ax.set_yticks(y_pos)
        ax.set_yticklabels([s[2] for s in specs], fontsize=8.5)
        ax.set_xlim(xlim)
        ax.set_ylim(-1.15, len(specs) - 0.35)
        ax.set_title(title, loc="left", pad=9, fontsize=10.3)
        ax.set_xlabel("Élasticité cumulée Σβ (IC 90 % épais / 95 % fin, HAC Student-t)")
        ax.legend(loc="lower left", fontsize=7.8, ncol=2)

    plot_panel(
        ax1, t15[t15["bloc"] == "E1_credit_cycle"], q_order,
        "A. Trimestriel F3 (2015-Q3 – 2026-Q2, n=44, k=0..2)", df_offset=5, xlim=(-0.78, 1.58)
    )
    plot_panel(
        ax2, t15[t15["bloc"] == "E1_robustesse_annuelle"], a_order,
        "B. Robustesse annuelle F2 (*INDICATIF n < 35, k=0..1)", df_offset=4, xlim=(-2.3, 10.6)
    )

    fig.suptitle(
        "Élasticité cumulée du crédit bancaire au cycle économique : sensibilité au choc Covid",
        fontsize=12.6, fontweight="bold", x=0.015, ha="left", y=1.03,
    )
    fig.subplots_adjust(bottom=0.19, top=0.87)
    add_footer(
        fig,
        "Sources : BAM, HCP (B2014), WDI (PIB rétropolé B2014) ; calculs 10_econometrics_1c.py. "
        "Écarts-types HAC Newey-West (maxlags=4 trim., 2 ann., use_t=True). *F2 : n=23 (02–25) et n=17 (08–25), à titre indicatif."
    )
    save_fig(fig, "G10_elasticite_credit_cycle.png")


def chart_g11(t16: pd.DataFrame) -> None:
    """3 panneaux : pass-through mensuel BDT/DAT, trimestriel F4 m2018, asymétrie M+6."""
    fig, (ax1, ax2, ax3) = plt.subplots(
        1, 3, figsize=(14.4, 5.2), gridspec_kw={"width_ratios": [1.05, 1.15, 1.0], "wspace": 0.27}
    )

    # Panneau A : Mensuel symétrique BDT & DAT
    m_sym = t16[t16["modele"] == "symetrique_DL0_6"]
    series_a = [
        ("bdt_52s", "BDT 52s (n=274)", NAVY, "-o"),
        ("bdt_2a", "BDT 2A (n=274)", TEAL, "-s"),
        ("bdt_5a", "BDT 5A (n=274)", EMERALD, "-^"),
        ("bdt_10a", "BDT 10A (n=274)", "#334155", "-D"),
        ("dat_6m", "DAT 6M (n=158)", AMBER, "--o"),
        ("dat_12m", "DAT 12M (n=158)", CRIMSON, "--s"),
    ]
    for v, lbl, col, fmt in series_a:
        s = m_sym[m_sym["variable_dep"] == v].sort_values("horizon_num")
        ax1.plot(s["horizon_num"], s["cumul_pb_pour_100pb"], fmt, color=col, lw=1.9, ms=4.5, label=lbl)
    ax1.axhline(100, color="#94A3B8", ls=":", lw=1.0)
    ax1.axhline(0, color="#475569", lw=0.7)
    ax1.set_xticks([0, 1, 3, 6])
    ax1.set_xticklabels(["M+0", "M+1", "M+3", "M+6"])
    ax1.set_ylim(-18, 160)
    ax1.set_ylabel("pb cumulés pour +100 pb de TD")
    ax1.set_title("A. Marchés BDT & dépôts DAT\n(mensuel, DL k=0..6)", loc="left", pad=8, fontsize=10.1)
    ax1.legend(loc="upper center", fontsize=7.1, ncol=2)

    # Panneau B : Trimestriel F4 m2018 (INDICATIF n=33)
    q_f4 = t16[t16["etape"] == "E2_trimestriel_F4_m2018"]
    series_b = [
        ("deb_global", "Global", NAVY, "-o"),
        ("deb_tresorerie", "Trésorerie", CRIMSON, "-s"),
        ("deb_tpme", "TPME", AMBER, "-^"),
        ("deb_equipement", "Équipement", TEAL, "-D"),
        ("deb_particuliers", "Particuliers", EMERALD, "--o"),
        ("deb_conso", "Conso", "#7C3AED", "--s"),
        ("deb_immobilier", "Immobilier", SLATE, ":^"),
    ]
    for v, lbl, col, fmt in series_b:
        s = q_f4[q_f4["variable_dep"] == v].sort_values("horizon_num")
        ax2.plot(s["horizon_num"], s["cumul_pb_pour_100pb"], fmt, color=col, lw=1.8, ms=4.3, label=lbl)
    ax2.axhline(100, color="#94A3B8", ls=":", lw=1.0)
    ax2.axhline(0, color="#475569", lw=0.7)
    ax2.set_xticks([0, 1, 2, 3])
    ax2.set_xticklabels(["T+0", "T+1", "T+2", "T+3"])
    ax2.set_ylim(-100, 155)
    ax2.set_title("B. Taux débiteurs F4 m2018\n(INDICATIF n=33, DL k=0..3)", loc="left", pad=8, fontsize=10.1)
    ax2.legend(loc="lower right", fontsize=7.1, ncol=2)

    # Panneau C : Asymétrie hausse vs baisse à M+6 (Wald)
    asym_vars = ["bdt_52s", "bdt_2a", "bdt_5a", "bdt_10a", "dat_6m", "dat_12m"]
    asym_lbls = ["BDT\n52s", "BDT\n2A", "BDT\n5A", "BDT\n10A", "DAT\n6M", "DAT\n12M"]
    x = np.arange(len(asym_vars))
    w = 0.34
    h_df = t16[(t16["modele"] == "asym_hausse_M") & (t16["horizon_num"] == 6)].set_index("variable_dep")
    b_df = t16[(t16["modele"] == "asym_baisse_M") & (t16["horizon_num"] == 6)].set_index("variable_dep")

    h_vals = [float(h_df.loc[v, "cumul_pb_pour_100pb"]) for v in asym_vars]
    b_vals = [float(b_df.loc[v, "cumul_pb_pour_100pb"]) for v in asym_vars]
    h_err = [float(h_df.loc[v, "ci90_high_pb"] - h_df.loc[v, "cumul_pb_pour_100pb"]) for v in asym_vars]
    b_err = [float(b_df.loc[v, "ci90_high_pb"] - b_df.loc[v, "cumul_pb_pour_100pb"]) for v in asym_vars]
    wp = [float(h_df.loc[v, "wald_asym_pval"]) for v in asym_vars]

    ax3.bar(x - w / 2, h_vals, w, yerr=h_err, color=CRIMSON, alpha=0.82, capsize=2.5,
            error_kw={"lw": 0.9, "ecolor": "#475569"}, label="Hausses ΔTD+")
    ax3.bar(x + w / 2, b_vals, w, yerr=b_err, color=TEAL, alpha=0.85, capsize=2.5,
            error_kw={"lw": 0.9, "ecolor": "#475569"}, label="Baisses ΔTD−")
    ax3.axhline(100, color="#94A3B8", ls=":", lw=1.0)
    ax3.axhline(0, color="#475569", lw=0.7)
    for i in range(len(asym_vars)):
        top = max(h_vals[i] + h_err[i], b_vals[i] + b_err[i])
        ax3.text(x[i], top + 6, f"p={wp[i]:.2f}", ha="center", va="bottom", fontsize=6.7, color="#334155")
    ax3.set_xticks(x)
    ax3.set_xticklabels(asym_lbls, fontsize=7.9)
    ax3.set_ylim(-35, 255)
    ax3.set_title("C. Asymétrie cumulée à M+6\n(IC 90 % ; p Wald égalité)", loc="left", pad=8, fontsize=10.1)
    ax3.legend(loc="upper center", fontsize=7.3, ncol=2)

    fig.suptitle(
        "Transmission dynamique du taux directeur BAM (+100 pb) vers la courbe BDT, les DAT et les taux débiteurs",
        fontsize=12.3, fontweight="bold", x=0.015, ha="left", y=1.03,
    )
    fig.subplots_adjust(bottom=0.18, top=0.84)
    add_footer(
        fig,
        "Sources : BAM (TD, BDT, DAT, enquête taux débiteurs m2018) ; calculs 10_econometrics_1c.py. HAC Newey-West (use_t=True). "
        "Faible puissance du test d'asymétrie : seulement 4 hausses TD (BDT) et 3 hausses (DAT)."
    )
    save_fig(fig, "G11_passthrough_dynamique.png")


def chart_g12(t15: pd.DataFrame, t15b: pd.DataFrame) -> None:
    """2 panneaux : décomposition Shapley CES 2015–2026 + profil retardé t+1..t+4 VA non agri."""
    sub = t15b[t15b["date"] >= "2015-01-01"].copy()
    sub["dt"] = pd.to_datetime(sub["date"])

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 5.2), gridspec_kw={"width_ratios": [1.35, 1.0], "wspace": 0.30}
    )

    # Panneau A : Décomposition Shapley mensuelle (barres empilées + ligne delta12)
    width_d = 24
    ax1.bar(sub["dt"], sub["contrib_numerateur_pt"], width=width_d, color=CRIMSON, alpha=0.78,
            label="Effet numérateur (Δ encours CES)")
    ax1.bar(sub["dt"], sub["contrib_denominateur_pt"], width=width_d, color=TEAL, alpha=0.80,
            label="Effet dénominateur (−Δ crédit total)")
    ax1.plot(sub["dt"], sub["delta12_taux_ces_pt"], color=NAVY, lw=1.9, label="Δ12 Taux de CES (pt)")
    ax1.axhline(0, color="#334155", lw=0.8)
    ax1.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2021-01-01"), color=BG_BAND, zorder=0, label="Choc Covid 2020")
    ax1.xaxis.set_major_locator(mdates.YearLocator(2))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax1.set_ylabel("Variation sur 12 mois (points de %)")
    ax1.set_ylim(-1.15, 1.38)
    ax1.set_title("A. Décomposition exacte de Δ12 Taux CES (2015–oct. 2026)", loc="left", pad=8, fontsize=10.3)
    ax1.legend(loc="upper right", fontsize=7.4, ncol=2)
    # Annotation oct. 2026
    last = sub.iloc[-1]
    ax1.annotate(
        f"Oct. 26 : {last['delta12_taux_ces_pt']:+.2f} pt\n(num. {last['contrib_numerateur_pt']:+.2f} / dén. {last['contrib_denominateur_pt']:+.2f})",
        xy=(last["dt"], last["delta12_taux_ces_pt"]),
        xytext=(pd.Timestamp("2022-09-01"), -1.03),
        arrowprops={"arrowstyle": "->", "color": NAVY, "lw": 0.9},
        fontsize=7.3, color=NAVY, bbox={"boxstyle": "round,pad=0.25", "fc": "white", "ec": LIGHT},
    )

    # Panneau B : Réponse retardée (t+1..t+4) à +1 pt de VA non agri (avec Covid)
    e3 = t15[(t15["bloc"] == "E3_ces_sensibilite") & (t15["variante"] == "avec_Covid")]
    row_taux = e3[e3["variable_dep"] == "d4_taux_ces_pt"].iloc[0]
    row_ln = e3[e3["variable_dep"] == "d4_ln_ces_pct"].iloc[0]

    lags = np.array([1, 2, 3, 4])
    b_taux = np.array([float(row_taux[f"beta_lag{k}"]) for k in lags])
    se_taux = np.array([float(row_taux[f"se_lag{k}"]) for k in lags])
    b_ln = np.array([float(row_ln[f"beta_lag{k}"]) for k in lags])
    se_ln = np.array([float(row_ln[f"se_lag{k}"]) for k in lags])
    t90 = stats.t.ppf(0.95, int(row_taux["n"]) - 7)

    # Double axe pour comparer Δ4 TauxCES (pb) et Δ4 ln(CES) (%)
    w = 0.34
    ax2.bar(lags - w / 2, b_taux * 100.0, w, yerr=t90 * se_taux * 100.0, color=NAVY, alpha=0.88,
            capsize=3, error_kw={"lw": 1.0, "ecolor": "#475569"},
            label=f"Δ4 Taux CES (pb ; Σ={row_taux['cumul_sum_beta']*100:.2f} pb, p<0,001)")
    ax2.set_ylabel("Δ4 Taux CES (pb pour +1 pt VA non agri.)", color=NAVY)
    ax2.tick_params(axis="y", labelcolor=NAVY)
    ax2.axhline(0, color="#475569", lw=0.8)
    ax2.set_ylim(-3.8, 1.2)
    ax2.set_xticks(lags)
    ax2.set_xticklabels(["t−1", "t−2", "t−3", "t−4"])

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.spines["right"].set_color(AMBER)
    ax2b.bar(lags + w / 2, b_ln, w, yerr=t90 * se_ln, color=AMBER, alpha=0.82,
             capsize=3, error_kw={"lw": 1.0, "ecolor": "#78350F"},
             label=f"Δ4 ln(CES) (% ; Σ={row_ln['cumul_sum_beta']:.2f} %, p<0,001)")
    ax2b.set_ylabel("Δ4 ln(Encours CES) (% pour +1 pt VA non agri.)", color="#B45309")
    ax2b.tick_params(axis="y", labelcolor="#B45309")
    ax2b.set_ylim(-0.38, 0.12)
    ax2b.grid(False)

    ax2.set_title("B. Réponse retardée des CES à +1 pt de VA non agri.\n(F3, n=42, IC 90 % HAC, avec dummy Covid)", loc="left", pad=8, fontsize=10.1)
    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="lower center", fontsize=7.2)

    fig.suptitle(
        "Créances en souffrance (CES) : effet dénominateur dominant en 2025–2026 et inertie au cycle non agricole",
        fontsize=12.2, fontweight="bold", x=0.015, ha="left", y=1.03,
    )
    fig.subplots_adjust(bottom=0.17, top=0.84)
    add_footer(
        fig,
        "Sources : BAM (CES, crédit total), HCP (VA non agricole B2014) ; calculs 10_econometrics_1c.py. "
        "Décomposition Shapley exacte (résidu max 6,2×10⁻¹⁵). R² adj = 0,37 (Taux CES) et 0,53 (ln Encours CES)."
    )
    save_fig(fig, "G12_ces_sensibilite_decomposition.png")


def chart_g13(t17: pd.DataFrame) -> None:
    """2 panneaux : profils DL k=0..6 (IC 90 %) + synthèse p-values Granger/cumul."""
    df = t17.set_index("relation")
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 5.2), gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.30}
    )

    lags = np.arange(7)
    t90 = stats.t.ppf(0.95, 292 - 20)

    def plot_dl(ax, rel, label, color, marker, shift_x=0.0):
        r = df.loc[rel]
        b = np.array([float(r[f"dl_beta_{k}"]) for k in lags])
        se = np.array([float(r[f"dl_se_{k}"]) for k in lags])
        ax.errorbar(
            lags + shift_x, b, yerr=t90 * se, fmt=marker + "-", color=color, lw=1.7,
            ms=4.8, capsize=2.8, elinewidth=1.0, alpha=0.92,
            label=f"{label}\n(Σ={r['dl_cumul_0_6']:+.2f}, p={r['dl_cumul_pval']:.3f} | Gr.3={r['granger_p3_pval']:.3f})",
        )

    # Panneau A : Crédit SNF privées (éviction BDT/Actif vs Refinancement/Actif)
    plot_dl(ax1, "eviction_bdt_vers_credit_priv", "Δ(BDT/Actif) → Δln(Crédit privé)", CRIMSON, "o", -0.10)
    plot_dl(ax1, "refinancement_vers_credit_priv", "Δ(Refin. BAM/Actif) → Δln(Crédit privé)", TEAL, "s", +0.10)
    ax1.axhline(0, color="#334155", lw=0.85, ls="--")
    ax1.set_xticks(lags)
    ax1.set_xticklabels([f"M+{k}" for k in lags])
    ax1.set_ylabel("Effet sur Δln(Crédit SNF privées) (%)")
    ax1.set_title("A. Canal d'éviction souveraine vs refinancement BAM\n(réponse mensuelle, IC 90 % HAC)", loc="left", pad=8, fontsize=10.1)
    ax1.legend(loc="lower right", fontsize=7.4)

    # Panneau B : Moteurs du refinancement BAM (CF/M3 & AOR/M3)
    plot_dl(ax2, "cf_m3_vers_refinancement", "Δ(CF/M3) → Δ(Refin. BAM/Actif)", AMBER, "o", -0.10)
    plot_dl(ax2, "aor_m3_vers_refinancement", "Δ(AOR/M3) → Δ(Refin. BAM/Actif)", NAVY, "s", +0.10)
    ax2.axhline(0, color="#334155", lw=0.85, ls="--")
    ax2.set_xticks(lags)
    ax2.set_xticklabels([f"M+{k}" for k in lags])
    ax2.set_ylabel("Effet sur Δ(Refin. BAM/Actif) (pt)")
    ax2.set_title("B. Facteurs autonomes → refinancement BAM\n(réponse mensuelle, IC 90 % HAC)", loc="left", pad=8, fontsize=10.1)
    ax2.legend(loc="upper right", fontsize=7.4)

    fig.suptitle(
        "Liquidité bancaire, refinancement BAM et éviction souveraine : effets dynamiques mensuels (2002–2026)",
        fontsize=12.2, fontweight="bold", x=0.015, ha="left", y=1.03,
    )
    fig.subplots_adjust(bottom=0.17, top=0.84)
    add_footer(
        fig,
        "Sources : BAM (F1 mensuel, n=292, 2002–oct. 2026) ; calculs 10_econometrics_1c.py. "
        "Contrôles : 11 dummies saisonnières mensuelles + ΔIPC long. HAC Newey-West (maxlags=6, use_t=True). Gr.3 = p-value Granger (p=3)."
    )
    save_fig(fig, "G13_liquidite_eviction_granger.png")


def main() -> None:
    print("=== Sprint 1C (Passe 1) — Génération des graphiques G10–G13 ===")
    t15 = pd.read_csv(TAB_DIR / "tab_15_elasticites_credit_ces.csv")
    t15b = pd.read_csv(TAB_DIR / "tab_15b_ces_decomposition_mensuelle.csv")
    t16 = pd.read_csv(TAB_DIR / "tab_16_passthrough_dynamique.csv")
    t17 = pd.read_csv(TAB_DIR / "tab_17_eviction_granger.csv")
    chart_g10(t15)
    chart_g11(t16)
    chart_g12(t15, t15b)
    chart_g13(t17)


if __name__ == "__main__":
    main()
