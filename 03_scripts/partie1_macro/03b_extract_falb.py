"""
03b_extract_falb.py
Extraction reproductible des Facteurs Autonomes de Liquidité Bancaire (FALB) annuels (2007-2025)
depuis les Rapports annuels officiels de Bank Al-Maghrib (01_raw/partie1_macro/bam/bam_ra_*.pdf).

Conventions de signe strictes (unifiées sur toute la série) :
  - Position structurelle de liquidité (PSLB) = AOR + PNT_liq + Autres - CF
    (négatif = déficit structurel avant réserves obligatoires)
  - Excédent (+) ou besoin (-) de liquidité bancaire = PSLB - Réserves obligatoires
    (négatif = besoin de refinancement des banques auprès de BAM)
  - Effets annuels (variation Déc N - Déc N-1, en MDH) :
      > 0 = effet expansif (apporte de la liquidité aux banques)
      < 0 = effet restrictif (ponctionne la liquidité des banques)
    En particulier : effet_circulation_fiduciaire_mdh = -(CF_dec_N - CF_dec_N-1).
    Identité exacte : effet_cf + effet_aor + effet_tresor + effet_autres == delta_pslb_dec_dec_mdh.
  - Note critique vérifiée dans les PDF : dans les RA 2024 et RA 2025 (Tableau A7.3),
    BAM affiche la « Position nette du Trésor » avec le signe opposé (positif) à celui des
    éditions 2008–2023. Le script applique PNT_liq = -PNT_affiche pour 2024–2025 afin que
    l'identité PSLB = AOR + PNT_liq + Autres - CF soit vérifiée sur chaque mois.

Sortie : 02_clean/partie1_macro/falb_annuel.csv
"""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

import fitz
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW_BAM = ROOT / "01_raw" / "partie1_macro" / "bam"
CLEAN_DIR = ROOT / "02_clean" / "partie1_macro"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)


def parse_fr_int(tok: str) -> float:
    s = tok.strip().replace("\xa0", "").replace(" ", "").replace("−", "-")
    if s in ("", "-", "–"):
        return 0.0
    # Some RA 2012 typos have "- .675"
    s = s.replace("-.", "-0.").replace("+.", "0.")
    if re.match(r"^-?\.\d{3}$", s):
        s = s.replace(".", "")
    # Thousands separator "." in RA 2008-2021 (sometimes comma absent)
    if s.count(".") >= 1 and re.match(r"^-?\d{1,3}(\.\d{3})+$", s):
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return np.nan


def extract_row_nums(tokens_in_x: list[tuple[float, str]], expected: int = 13) -> list[float]:
    """
    Reconstruct exactly `expected` signed integers from rotated text tokens ordered by descending y0
    (left-to-right in landscape view: Dec N-1, Jan N, ..., Dec N).
    Handles split thousands like ['444', '273'] and detached minus signs like ['-', '128', '026'].
    """
    joined = " ".join(t for _, t in sorted(tokens_in_x, reverse=True))
    joined = joined.replace("−", "-")
    # First normalize detached minus signs before numbers: "- 1.234" -> "-1.234", "- 675" -> "-675"
    joined = re.sub(r"-\s+(\d)", r"-\1", joined)
    joined = re.sub(r"-\s+(\.\d{3})", r"-\1", joined)
    # Remove trailing footnote markers inside words (not relevant in data rows)
    raw_toks = joined.split()

    # Check if tokens already form 13 standalone values (e.g. dot-thousands like 124.288 or "-")
    if len(raw_toks) == expected:
        return [parse_fr_int(t) for t in raw_toks]

    # Otherwise, handle space-thousands (RA 2022-2025): merge groups of 3-digit suffix chunks
    # e.g. ['444', '273', '439', '642', ...] or ['-128', '026', ...] or ['7', '466', ...]
    # Better: regex matches standalone "-", or signed 1-3 digit + space + 3 digits, or 1-3 digit
    # Note: in RA 2025, line "Billets et Monnaies" has some cells separated by single space vs double space!
    # We reconstruct using exact token list from PyMuPDF with y0 gaps when needed, or greedy merge:
    if len(raw_toks) == 2 * expected:
        # Every value is a pair (head, 3-digit tail)
        vals = []
        for i in range(0, len(raw_toks), 2):
            vals.append(parse_fr_int(raw_toks[i] + raw_toks[i + 1]))
        return vals

    # General greedy merge: if a token is strictly 3 digits and previous token is 1-3 digits (optional -)
    # and we still have too many tokens, merge them when unambiguous; otherwise use y-coordinate gap clustering!
    merged: list[str] = []
    # Sort descending y0 (left to right in landscape)
    ordered = sorted(tokens_in_x, reverse=True)
    # First detect if we have lone '-' tokens acting as minus sign vs zero placeholder
    # Group spans by horizontal gap (dy between consecutive chunks)
    # Wait: in RA 2022-2025 each cell is actually written as e.g. "128 026" inside ONE span or two adjacent spans.
    # Split each span's text cleanly:
    flat = []
    for y0, txt in ordered:
        t = txt.replace("−", "-").strip()
        if not t:
            continue
        # Preserve internal double-space splits inside one line string
        parts = [p for p in re.split(r"\s{2,}", t) if p.strip()]
        for p in parts:
            flat.append(p.strip())
    if len(flat) == expected:
        return [parse_fr_int(p) for p in flat]

    # Try merging flat tokens matching regex numbers with space thousands
    # Build one normalized string and extract patterns
    s_all = " ".join(flat)
    s_all = re.sub(r"-\s+(\d)", r"-\1", s_all)
    # In RA 2022-2025, numbers >= 1000 have form (-?\d{1,3} \d{3}) while 0 is "-" and small ints are \d{1,3}
    # If all non-'-' items are pairs, regex (-?\d{1,3}\s\d{3}|-?\d+|-) handles exact counts
    toks2 = re.findall(r"-?\d{1,3}\s\d{3}|-?\d+|-", s_all)
    if len(toks2) == expected:
        return [parse_fr_int(t) for t in toks2]

    # Fallback: split dots too
    toks3 = re.findall(r"-?\d{1,3}\.\d{3}|-?\d+|-", s_all)
    if len(toks3) == expected:
        return [parse_fr_int(t) for t in toks3]

    raise ValueError(f"Expected {expected} numbers, got {len(raw_toks)}/{len(flat)}/{len(toks2)}: {joined[:200]}")


def extract_a73_table(yr: int, pidx: int, pnt_sign_flip: bool = False) -> pd.DataFrame:
    """
    Extract rotated Tableau A7.3 / XI-1 / A8.3 from a BAM Annual Report PDF.
    Returns DataFrame indexed by month label [0..12] (0=Dec N-1, 1=Jan N, ..., 12=Dec N).
    """
    doc = fitz.open(RAW_BAM / f"bam_ra_{yr}.pdf")
    page = doc[pidx]
    d = page.get_text("dict")
    rot = []
    for b in d["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            dx, dy = l["dir"]
            if round(dx, 1) == 0.0 and round(dy, 1) == -1.0:
                txt = "".join(s["text"] for s in l["spans"]).strip()
                if not txt:
                    continue
                x0, y0, x1, y1 = l["bbox"]
                rot.append(((x0 + x1) / 2.0, y0, txt))

    # Bucket into x-rows (tolerance ~5pt; RA 2010 splits some lines by 4pt, so merge adjacent numeric bands!)
    rows_raw = defaultdict(list)
    for xc, y0, txt in rot:
        rows_raw[round(xc / 4) * 4].append((y0, txt))

    # Reconstruct labeled bands by scanning sorted x-positions
    def row_text(xlist):
        return " ".join(t for _, t in sorted(xlist, reverse=True))

    # Identify exact data lines via label + value count (handle split x-bands for RA 2010)
    merged_bands = []
    xs = sorted(rows_raw)
    i = 0
    while i < len(xs):
        xk = xs[i]
        items = list(rows_raw[xk])
        txt = row_text(items)
        # Check if it contains only numbers (no alpha label) and previous band had fewer than 13 numbers -> merge
        has_alpha = bool(re.search(r"[A-Za-zÀ-ÿ]{3,}", txt))
        if not has_alpha and yr == 2010 and merged_bands:
            prev_x, prev_items = merged_bands[-1]
            if xk - prev_x <= 6 and not re.search(r"[A-Za-zÀ-ÿ]{3,}", row_text(prev_items)):
                merged_bands[-1] = (prev_x, prev_items + items)
                i += 1
                continue
        merged_bands.append((xk, items))
        i += 1

    # Extract key rows
    out = {}
    for xk, items in merged_bands:
        # Strip non-numeric label prefixes (keep tokens that are purely numeric/dot/minus/space)
        ordered = sorted(items, reverse=True)
        # Separate label prefix (first token(s) containing letters) and numeric tokens
        lbl_parts = []
        num_items = []
        started_nums = False
        for y0, t in ordered:
            tt = t.strip()
            if not started_nums and re.search(r"[A-Za-zÀ-ÿ]", tt):
                lbl_parts.append(tt)
            else:
                if re.match(r"^[\d\s.,\-−–]+$", tt):
                    started_nums = True
                    num_items.append((y0, tt))
        if not num_items:
            continue
        lbl = " ".join(lbl_parts).lower()
        key = None
        if "billets" in lbl:
            key = "cf"
        elif "position nette du tr" in lbl:
            key = "pnt"
        elif "avoirs nets de change" in lbl or "réserves nettes de change" in lbl:
            key = "aor"
        elif "autres facteurs" in lbl:
            key = "autres"
        elif "position structurelle" in lbl or "effet des falb" in lbl:
            key = "pslb"
        elif "réserves obligatoires" in lbl or "reserves obligatoires" in lbl:
            key = "ro"
        elif "excédent ou besoin" in lbl or "excedent ou besoin" in lbl:
            key = "besoin"
        elif "interventions de bam" in lbl:
            key = "interventions"
        # Special case: RA 2012/2014/2015/2016/2017/2020-2025 sometimes put PSLB / Interventions label on adjacent x
        if key is None and lbl == "":
            # Check previous or next band text for label hint
            idx_cur = [b[0] for b in merged_bands].index(xk)
            adj_lbl = ""
            if idx_cur > 0:
                adj_lbl += " " + row_text(merged_bands[idx_cur - 1][1]).lower()
            if "position structurelle" in adj_lbl or "effet des falb" in adj_lbl:
                key = "pslb"
            elif "interventions de bam" in adj_lbl:
                key = "interventions"
            elif "autres facteurs" in adj_lbl:
                key = "autres"
            elif "réserves obligatoires" in adj_lbl:
                key = "ro"
            elif "excédent ou besoin" in adj_lbl:
                key = "besoin"
            elif "position nette du tr" in adj_lbl:
                key = "pnt"
            elif "avoirs nets de change" in adj_lbl or "réserves nettes de change" in adj_lbl:
                key = "aor"
            elif "billets" in adj_lbl:
                key = "cf"
        if key and key not in out:
            # Handle RA 2020-2025 case where a number sits inside one multi-space string
            try:
                vals = extract_row_nums(num_items, expected=13)
                out[key] = vals
            except ValueError as e:
                print(f"  [WARN] RA {yr} key={key} x={xk}: {e}")

    # RA 2010 special fallback: labels on different x-offsets than numbers (already verified visually)
    if yr == 2010 and len(out) < 8:
        num_rows = []
        for xk, items in merged_bands:
            ordered = sorted(items, reverse=True)
            num_items = [(y0, t.strip()) for y0, t in ordered if re.match(r"^[\d\s.,\-−–]+$", t.strip())]
            if len(num_items) >= 10:
                vals = extract_row_nums(num_items, expected=13)
                num_rows.append((xk, vals))
        # Verified order in RA 2010 p.255: cf, pnt, aor, autres, pslb, ro, besoin, interventions, ...
        expected_order = ["cf", "pnt", "aor", "autres", "pslb", "ro", "besoin", "interventions"]
        out = {k: num_rows[i][1] for i, k in enumerate(expected_order)}

    df = pd.DataFrame(out)
    if pnt_sign_flip and "pnt" in df.columns:
        df["pnt"] = -df["pnt"]
    return df


def verify_and_build() -> pd.DataFrame:
    # Levels PDFs: (year, 0-based page idx, pnt_sign_flip, source_doc, page_label)
    level_specs = [
        (2008, 255, False, "BAM RA 2008", "p.256 Tab XI-1"),
        (2010, 254, False, "BAM RA 2010", "p.255 Tab A8.3"),
        (2017, 252, False, "BAM RA 2017", "p.253 Tab A7.3"),
        (2018, 262, False, "BAM RA 2018", "p.263 Tab A7.3"),
        (2019, 276, False, "BAM RA 2019", "p.277 Tab A7.3"),
        (2020, 302, False, "BAM RA 2020", "p.303 Tab A7.3"),
        (2021, 306, False, "BAM RA 2021", "p.307 Tab A7.3"),
        (2022, 318, False, "BAM RA 2022", "p.319 Tab A7.3"),
        (2023, 316, False, "BAM RA 2023", "p.317 Tab A7.3"),
        (2024, 316, True,  "BAM RA 2024", "p.317 Tab A7.3"),
        (2025, 318, True,  "BAM RA 2025", "p.319 Tab A7.3"),
    ]
    # Monthly variations PDFs: (year, 0-based page idx, prose_besoin_mmdh, prose_pslb_mmdh, prose_ro_mmdh, prose_interv_mmdh, source_doc, page_label)
    # Note: sign in prose: negative = deficit / need
    var_specs = [
        (2012, 275, -61800.0, -41300.0, 20500.0, 62000.0, "BAM RA 2012", "p.114 prose + p.276 Tab A7.3"),
        (2014, 257, -52800.0, -42600.0, np.nan,  54700.0, "BAM RA 2014", "p.154 prose + p.258 Tab A7.3"),
        (2015, 263, -32700.0, np.nan,   np.nan,  34600.0, "BAM RA 2015", "p.160 prose + p.264 Tab A7.3"),
        (2016, 271, -14400.0, np.nan,   np.nan,  15500.0, "BAM RA 2016", "p.167 prose + p.272 Tab A7.3 ; interv. RA 2017 p.157"),
    ]

    records: dict[int, dict] = {}

    # 1. Levels PDFs
    print("=== Checking LEVELS A7.3 tables ===")
    for yr, pidx, flip, sdoc, plbl in level_specs:
        df = extract_a73_table(yr, pidx, pnt_sign_flip=flip)
        missing = [k for k in ["cf", "pnt", "aor", "autres", "pslb", "ro", "besoin", "interventions"] if k not in df.columns]
        if missing:
            raise RuntimeError(f"RA {yr} missing cols: {missing}; got {list(df.columns)}")
        # Check exact identity PSLB == AOR + PNT_liq + Autres - CF on all 13 rows
        calc_pslb = df["aor"] + df["pnt"] + df["autres"] - df["cf"]
        err_pslb = (calc_pslb - df["pslb"]).abs()
        err_bes = ((df["pslb"] - df["ro"]) - df["besoin"]).abs()
        print(f"  RA {yr}: max|PSLB_err|={err_pslb.max():.1f} MDH | max|Besoin_err|={err_bes.max():.1f} MDH | PNT_flip={flip}")
        # Compute 12-month average (rows 1..12 = Jan..Dec of year yr)
        sub = df.iloc[1:13]
        # Compute annual effects = Dec N (row 12) - Dec N-1 (row 0)
        d_cf = -(df.iloc[12]["cf"] - df.iloc[0]["cf"])  # restrictive when CF rises
        d_aor = df.iloc[12]["aor"] - df.iloc[0]["aor"]
        d_pnt = df.iloc[12]["pnt"] - df.iloc[0]["pnt"]
        d_aut = df.iloc[12]["autres"] - df.iloc[0]["autres"]
        d_pslb = df.iloc[12]["pslb"] - df.iloc[0]["pslb"]
        id_err = abs((d_cf + d_aor + d_pnt + d_aut) - d_pslb)
        note_parts = ["Moy. 12 mois (janv-déc) et effets annuels (déc N - déc N-1)"]
        if flip:
            note_parts.append("PNT inversé (signe affiché inversé dans RA 2024-2025 vs 2008-2023)")
        if yr == 2021:
            note_parts.append("Allocation DTS sept. 2021 : reclassement AOR <-> Autres, PSLB inchangée")
        if yr == 2018:
            note_parts.append("Coquille PDF BAM Juil-18 : imprimé -64 484 MDH vs PSLB - RO = -63 784 MDH (écart 700 MDH)")
        if id_err > 10:
            note_parts.append(f"Ecart arrondi/révision Déc-1 : {id_err:.0f} MDH")
        records[yr] = {
            "annee": yr,
            "date": f"{yr}-12-31",
            "besoin_liquidite_moy_mdh": round(float(sub["besoin"].mean()), 1),
            "pslb_moy_mdh": round(float(sub["pslb"].mean()), 1),
            "reserves_obligatoires_moy_mdh": round(float(sub["ro"].mean()), 1),
            "effet_circulation_fiduciaire_mdh": round(float(d_cf), 1),
            "effet_aor_mdh": round(float(d_aor), 1),
            "effet_tresor_mdh": round(float(d_pnt), 1),
            "effet_autres_facteurs_mdh": round(float(d_aut), 1),
            "delta_pslb_dec_dec_mdh": round(float(d_pslb), 1),
            "interventions_bam_moy_mdh": round(float(sub["interventions"].mean()), 1),
            "source_doc": sdoc,
            "page_source": plbl,
            "notes": " ; ".join(note_parts),
        }

    # 2. Monthly variations PDFs (2012, 2014, 2015, 2016)
    print("\n=== Checking VARIATIONS A7.3 tables ===")
    for yr, pidx, bes_m, pslb_m, ro_m, int_m, sdoc, plbl in var_specs:
        df = extract_a73_table(yr, pidx, pnt_sign_flip=False)
        sub = df.iloc[1:13]
        # Identity on monthly variations: delta_PSLB = delta_AOR + delta_PNT + delta_Autres - delta_CF
        calc_dp = sub["aor"] + sub["pnt"] + sub["autres"] - sub["cf"]
        err_dp = (calc_dp - sub["pslb"]).abs()
        print(f"  RA {yr} (vars): max|dPSLB_err|={err_dp.max():.1f} MDH")
        if yr == 2016:
            # Verify BAM typesetter 1-column right-shift on CF (Dec-15 '-66' duplicated in Jan-16, Dec-16 truncated)
            cf_shifted_11 = df["cf"].iloc[2:13].reset_index(drop=True)
            sub_11 = sub.iloc[:11].reset_index(drop=True)
            err_11 = ((sub_11["aor"] + sub_11["pnt"] + sub_11["autres"] - cf_shifted_11) - sub_11["pslb"]).abs()
            print(f"  RA 2016 (vars, raw cf): max|dPSLB_err|={err_dp.max():.1f} MDH | 11m shifted cf check: max|dPSLB_err|={err_11.max():.1f} MDH")
            d_aor = float(sub["aor"].sum())
            d_pnt = float(sub["pnt"].sum())
            d_aut = float(sub["autres"].sum())
            d_pslb = float(sub["pslb"].sum())
            implied_dec16_cf = float(sub.iloc[11]["aor"] + sub.iloc[11]["pnt"] + sub.iloc[11]["autres"] - sub.iloc[11]["pslb"])
            implied_ann_cf_eff = -(float(cf_shifted_11.sum()) + implied_dec16_cf)
            d_cf = np.nan
            note = (
                "Moy. besoin issue de RA 2016 p.167 (-14 400 MDH) et interv. moy. issue de RA 2017 p.157 (15 500 MDH) ; "
                "effets AOR/Trésor/Autres/ΔPSLB = somme 12 var. mensuelles Tab A7.3 ; "
                f"CF annuel laissé NA (coquille PDF BAM p.272 : Déc-15 '-66' dupliqué en Janv-16 décalant Billets et Monnaies d'1 col. et tronquant Déc-16 ; "
                f"vérif. 11 mois Janv-Nov décalée exacte à {err_11.max():.1f} MDH ; CF Déc-16 implicite = {implied_dec16_cf:+.0f} MDH, effet annuel implicite = {implied_ann_cf_eff:+.0f} MDH)"
            )
        else:
            d_cf = -float(sub["cf"].sum())
            d_aor = float(sub["aor"].sum())
            d_pnt = float(sub["pnt"].sum())
            d_aut = float(sub["autres"].sum())
            d_pslb = float(sub["pslb"].sum())
            note = "Moy. annuelles issues de la prose officielle (MMDH->MDH) ; effets annuels = somme des 12 variations mensuelles Tab A7.3"
            if yr == 2012:
                note += " ; écarts source PDF BAM p.276 sur Mai-12 (+83 MDH) et Juin-12 (-39 MDH)"
        records[yr] = {
            "annee": yr,
            "date": f"{yr}-12-31",
            "besoin_liquidite_moy_mdh": bes_m,
            "pslb_moy_mdh": pslb_m,
            "reserves_obligatoires_moy_mdh": ro_m,
            "effet_circulation_fiduciaire_mdh": round(d_cf, 1) if pd.notna(d_cf) else np.nan,
            "effet_aor_mdh": round(d_aor, 1),
            "effet_tresor_mdh": round(d_pnt, 1),
            "effet_autres_facteurs_mdh": round(d_aut, 1),
            "delta_pslb_dec_dec_mdh": round(d_pslb, 1),
            "interventions_bam_moy_mdh": int_m,
            "source_doc": sdoc,
            "page_source": plbl,
            "notes": note,
        }

    # 3. Prose-only reference years (2007, 2009, 2011, 2013) quoted verbatim inside RA 2008, 2010, 2012, 2014, 2015
    prose_only = [
        (2007, -4500.0, 44800.0, np.nan, np.nan, "BAM RA 2008", "p.108 prose", "Moy. annuelle citée en comparaison de 2008 ; détail FALB non publié dans les PDF téléchargés"),
        (2009, -17700.0, 22000.0, np.nan, np.nan, "BAM RA 2010", "p.110-111 prose", "Moy. annuelle citée en comparaison de 2010 ; détail FALB annuel NA"),
        (2011, -23700.0, -1100.0, 22600.0, 24000.0, "BAM RA 2012", "p.114 prose", "Moy. annuelle citée en comparaison de 2012 ; détail FALB annuel NA"),
        (2013, -69200.0, -53200.0, np.nan, 69600.0, "BAM RA 2014 & RA 2015", "RA14 p.154 / RA15 p.160", "PSLB 2013 = -42,6 - 10,6 = -53,2 MMDH ; besoin = -52,8 - 16,4 = -69,2 MMDH (RA15 p.160)"),
    ]
    for yr, bes_m, pslb_m, ro_m, int_m, sdoc, plbl, note in prose_only:
        records[yr] = {
            "annee": yr,
            "date": f"{yr}-12-31",
            "besoin_liquidite_moy_mdh": bes_m,
            "pslb_moy_mdh": pslb_m,
            "reserves_obligatoires_moy_mdh": ro_m,
            "effet_circulation_fiduciaire_mdh": np.nan,
            "effet_aor_mdh": np.nan,
            "effet_tresor_mdh": np.nan,
            "effet_autres_facteurs_mdh": np.nan,
            "delta_pslb_dec_dec_mdh": np.nan,
            "interventions_bam_moy_mdh": int_m,
            "source_doc": sdoc,
            "page_source": plbl,
            "notes": note,
        }

    # Check 2014-2015 prose cross-check consistency note (RA 2016 p.167 cites 2014=52.8, 2015=33.2 vs RA 2015 p.160 cites 2014=52.3, 2015=32.7)
    records[2014]["notes"] += " ; révisé ultérieurement à -52 800 MDH dans RA 2016 p.167 (vs -52 300 MDH dans RA 2015 p.160)"
    records[2015]["notes"] += " ; révisé ultérieurement à -33 200 MDH dans RA 2016 p.167 (ici valeur RA 2015 p.160)"

    out_df = pd.DataFrame([records[y] for y in sorted(records)])
    out_path = CLEAN_DIR / "falb_annuel.csv"
    out_df.to_csv(out_path, index=False, encoding="utf-8", na_rep="NA")
    print(f"\n[OK] Saved {out_path}: shape={out_df.shape}")
    print(out_df[["annee", "besoin_liquidite_moy_mdh", "pslb_moy_mdh", "effet_circulation_fiduciaire_mdh", "effet_aor_mdh", "effet_tresor_mdh", "effet_autres_facteurs_mdh", "delta_pslb_dec_dec_mdh", "interventions_bam_moy_mdh"]].to_string(index=False))
    return out_df


if __name__ == "__main__":
    verify_and_build()
