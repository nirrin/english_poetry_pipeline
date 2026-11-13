#!/usr/bin/env python3
"""Reproducible poem-level stratified probability sampling from a *validated*
canonical poem dataset (e.g. analysis_ready_B.csv).

Sampling frame: one row per complete, dated, eligible canonical poem.
Sampling stratum: first-publication decade (1798-99 is a partial decade).
Modes: proportional, balanced, partially-balanced (mixture of both).

Without --max-poems-per-author, selection is SRSWOR within each stratum,
so inclusion_probability=n_h/N_h and sampling_weight=N_h/n_h are valid
for the supplied eligible corpus. These do NOT fix purposive selection of
Gutenberg source books or poem-level missingness.

With --max-poems-per-author, the input frame is deliberately truncated before
sampling. Conditional probabilities/weights are reported, but design weights
for the *original* eligible population are withheld, because this is not an
uncapped probability sample. Use this cap only for an explicitly labeled
training sensitivity experiment, not prevalence estimation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import random
import re
import sys
from pathlib import Path

import pandas as pd

START_YEAR, END_YEAR = 1798, 1929
LENGTH_BINS = [-1, 49, 149, 399, float("inf")]
LENGTH_LABELS = ["000-049", "050-149", "150-399", "400+"]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_random(seed: int, salt: str) -> random.Random:
    # A canonical sort + salted seed makes the draw invariant to input row order.
    code = f"{seed}|poetry-stratified-v2|{salt}".encode("utf-8")
    return random.Random(int.from_bytes(hashlib.sha256(code).digest(), "big"))


def column_values(df: pd.DataFrame, name: str, fallback: str = "Unknown") -> pd.Series:
    if name not in df.columns:
        return pd.Series(fallback, index=df.index, dtype=str)
    x = df[name].fillna("").astype(str).str.strip()
    return x.mask(x.eq(""), fallback)


def period_for_year(year: int, treatment: str) -> str:
    if treatment == "merge-1800s" and year < 1810:
        return "1798-1809"
    if year < 1800:
        return "1798-1799"
    lo = (year // 10) * 10
    return f"{lo}-{min(lo+9, END_YEAR)}"


def length_band(n_words: int) -> str:
    if n_words < 50:
        return LENGTH_LABELS[0]
    if n_words < 150:
        return LENGTH_LABELS[1]
    if n_words < 400:
        return LENGTH_LABELS[2]
    return LENGTH_LABELS[3]


def load_and_validate(path: Path, early_period: str) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    required = {"canonical_poem_id", "canonical_first_publication_year", "poem_text", "poet"}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"Missing required columns in analysis-ready data: {missing}")
    if df.empty:
        raise ValueError("No eligible poems: the input is empty")
    df = df.copy()
    for name in ("canonical_poem_id", "poem_text", "poet"):
        if df[name].astype(str).str.strip().eq("").any():
            raise ValueError(f"Blank values in required field {name}; fix the source dataset")
    if df.canonical_poem_id.duplicated().any():
        examples = df.loc[df.canonical_poem_id.duplicated(), "canonical_poem_id"].head(4).tolist()
        raise ValueError(f"Source is not deduplicated by canonical_poem_id: {examples}")
    raw_year = df["canonical_first_publication_year"].str.strip()
    if not raw_year.str.fullmatch(r"\d{4}").all():
        raise ValueError("All canonical_first_publication_year values must be verified 4-digit years")
    years = raw_year.astype(int)
    if not years.between(START_YEAR, END_YEAR).all():
        offending = sorted(set(years.loc[~years.between(START_YEAR, END_YEAR)].tolist()))
        raise ValueError(f"Poem years outside {START_YEAR}-{END_YEAR}: {offending}")
    df["year"] = years
    df["decade"] = (years // 10) * 10  # Retain historical decades for downstream analyses
    df["sampling_period"] = [period_for_year(int(y), early_period) for y in years]
    # Keep author IDs when available (stable across variant spellings), else display names.
    if "author_id" in df:
        author_id = df["author_id"].astype(str).str.strip()
        df["sampling_author"] = author_id.where(author_id.ne(""), df.poet.str.strip())
    else:
        df["sampling_author"] = df.poet.str.strip()
    df["sampling_country"] = column_values(df, "country")
    df["sampling_form"] = (
        column_values(df, "poetic_form") if "poetic_form" in df else
        column_values(df, "form") if "form" in df else
        column_values(df, "genre")
    )
    if "gutenberg_id" in df:
        df["sampling_source"] = column_values(df, "gutenberg_id")
    elif "pg_id" in df:
        df["sampling_source"] = column_values(df, "pg_id")
    else:
        df["sampling_source"] = column_values(df, "source_id")
    df["poem_word_count"] = df.poem_text.map(lambda x: len(re.findall(r"\b\w+(?:['’]\w+)?\b", str(x))))
    if df.poem_word_count.eq(0).any():
        raise ValueError("Some poems have zero words; check extracted texts")
    df["length_band"] = df.poem_word_count.map(length_band)
    return df.sort_values("canonical_poem_id", kind="stable").reset_index(drop=True)


def allocate_quotas(counts: pd.Series, n: int, balance_share: float, minimum: int) -> pd.Series:
    """Capacity-constrained, deterministic largest-remainder water-filling.

    n may equal the entire frame. Minimum is applied to *nonempty* strata,
    before assigning remaining draws by a convex mixture of equal/proportional.
    """
    counts = counts.sort_index().astype(int)
    if counts.empty or (counts <= 0).any():
        raise ValueError("Expected positive capacity in each observed stratum")
    if n < 0 or n > int(counts.sum()):
        raise ValueError("Quota target must be within [0, total capacity]")
    if not (0 <= balance_share <= 1):
        raise ValueError("balance_share must be in [0,1]")
    if minimum < 0:
        raise ValueError("min-per-stratum must be >= 0")
    quota = counts.clip(upper=minimum) if minimum else counts * 0
    quota = quota.astype(int)
    if int(quota.sum()) > n:
        raise ValueError(
            f"Requested {n} poems cannot satisfy a minimum of {minimum} per stratum "
            f"(requires {int(quota.sum())}); lower --min-per-stratum or increase --n"
        )
    if n == int(counts.sum()):
        return counts.copy()
    remaining = n - int(quota.sum())
    n_strata = len(counts)
    weights = (1 - balance_share) * counts.astype(float) / counts.sum() + balance_share / n_strata
    while remaining:
        active = [key for key in counts.index if int(quota.loc[key]) < int(counts.loc[key])]
        if not active:
            raise RuntimeError("Quota allocation exhausted available capacity unexpectedly")
        w = weights.loc[active] / float(weights.loc[active].sum())
        desired = remaining * w
        increments = {
            key: min(int(counts.loc[key] - quota.loc[key]), math.floor(float(desired.loc[key])))
            for key in active
        }
        gained = sum(increments.values())
        if gained:
            for key, size in increments.items():
                quota.loc[key] += size
            remaining -= gained
            continue
        # Largest fractional remainder; stable label tie-break.
        best = sorted(active, key=lambda key: (-float(desired.loc[key]), str(key)))[0]
        quota.loc[best] += 1
        remaining -= 1
    assert int(quota.sum()) == n
    assert (quota <= counts).all()
    return quota


def draw_by_period(frame: pd.DataFrame, quota: pd.Series, seed: int) -> pd.DataFrame:
    selected: set[str] = set()
    for period, group in frame.groupby("sampling_period", sort=True):
        k = int(quota.loc[period])
        if k:
            ids = sorted(group.canonical_poem_id.tolist())
            selected.update(make_random(seed, f"period:{period}").sample(ids, k))
    selected_rows = frame[frame.canonical_poem_id.isin(selected)].copy()
    if len(selected_rows) != int(quota.sum()):
        raise AssertionError("Sample size mismatch; possible duplicate canonical IDs")
    return selected_rows.sort_values(["year", "canonical_poem_id"], kind="stable").reset_index(drop=True)


def cap_author_frame(population: pd.DataFrame, max_per_author: int, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    if not max_per_author:
        return population.copy(), population.iloc[:0].copy()
    keep: set[str] = set()
    for author, group in population.groupby("sampling_author", sort=True):
        ids = sorted(group.canonical_poem_id.tolist())
        if len(ids) <= max_per_author:
            keep.update(ids)
        else:
            keep.update(make_random(seed, f"author-cap:{author}").sample(ids, max_per_author))
    retained = population[population.canonical_poem_id.isin(keep)].copy()
    excluded = population[~population.canonical_poem_id.isin(keep)].copy()
    return retained, excluded


def add_sampling_metadata(df: pd.DataFrame, quota: pd.Series, capacities: pd.Series, capped: bool) -> pd.DataFrame:
    df = df.copy()
    conditional_probability = {k: int(quota.loc[k]) / int(capacities.loc[k]) for k in capacities.index}
    conditional_weight = {k: (int(capacities.loc[k]) / int(quota.loc[k])) if int(quota.loc[k]) else None
                          for k in capacities.index}
    df["inclusion_probability_conditional"] = df.sampling_period.map(conditional_probability)
    df["sampling_weight_conditional"] = df.sampling_period.map(conditional_weight)
    # Only uncapped SRS per stratum supports these unconditional weights.
    df["inclusion_probability"] = "" if capped else df["inclusion_probability_conditional"]
    df["sampling_weight"] = "" if capped else df["sampling_weight_conditional"]
    df["design_weights_valid_for_full_frame"] = not capped
    return df


def stratum_report(population: pd.DataFrame, frame: pd.DataFrame, sample: pd.DataFrame, quota: pd.Series,
                   share: float, capped: bool) -> pd.DataFrame:
    rows = []
    for period, group in frame.groupby("sampling_period", sort=True):
        a = population[population.sampling_period == period]
        s = sample[sample.sampling_period == period]
        N = len(group)
        n = len(s)
        assert n == int(quota.loc[period])
        rows.append({
            "sampling_period": period, "observed_first_poem_year": int(group.year.min()),
            "observed_last_poem_year": int(group.year.max()), "eligible_population_poems": len(a),
            "sampling_frame_poems": N, "selected_poems": n,
            "eligible_population_authors": a.sampling_author.nunique(),
            "sampling_frame_authors": group.sampling_author.nunique(),
            "selected_authors": s.sampling_author.nunique(),
            "frame_share": N/len(frame), "sample_share": n/len(sample),
            "inclusion_probability_conditional": n/N,
            "sampling_weight_conditional": N/n if n else None,
            "inclusion_probability": "" if capped else n/N,
            "sampling_weight": "" if capped else (N/n if n else None),
            "sampling_frame_excluded_by_author_cap": len(a)-N,
            "zero_coverage": n == 0, "balanced_allocation_share": share,
        })
    return pd.DataFrame(rows)


def category_report(pop: pd.DataFrame, frame: pd.DataFrame, sample: pd.DataFrame, col: str) -> pd.DataFrame:
    all_counts = pop.groupby(col).size().rename("eligible_population_poems")
    frame_counts = frame.groupby(col).size().rename("sampling_frame_poems")
    sample_counts = sample.groupby(col).size().rename("selected_poems")
    result = pd.concat([all_counts, frame_counts, sample_counts], axis=1).fillna(0).astype(int).reset_index()
    result["population_share"] = result.eligible_population_poems/len(pop)
    result["sample_share"] = result.selected_poems/len(sample)
    result["share_difference"] = result.sample_share-result.population_share
    return result.sort_values(["eligible_population_poems",col], ascending=[False,True]).reset_index(drop=True)


def concentration(pop: pd.DataFrame, frame: pd.DataFrame, sample: pd.DataFrame, threshold: float) -> tuple[pd.DataFrame, list[str]]:
    records = []
    warnings = []
    for period in sorted(pop.sampling_period.unique()):
        for label, data in (("eligible_population", pop), ("sampling_frame", frame), ("selected_sample", sample)):
            part = data[data.sampling_period == period]
            if part.empty:
                row = {"sampling_period":period,"stage":label,"poems":0,"authors":0,
                       "top_author":"", "top_author_poems":0,"top_author_share":None,
                       "author_hhi":None,"above_threshold":False}
            else:
                counts = part.sampling_author.value_counts()
                top_author, top_count = counts.index[0], int(counts.iloc[0])
                top_share = top_count/len(part)
                row = {"sampling_period":period,"stage":label,"poems":len(part),"authors":len(counts),
                       "top_author":top_author,"top_author_poems":top_count,"top_author_share":top_share,
                       "author_hhi":float(((counts/len(part))**2).sum()),
                       "above_threshold":bool(top_share>threshold)}
                if label == "selected_sample" and top_share > threshold:
                    warnings.append(f"In {period}, top author {top_author!r} contributes {top_share:.1%} of sampled poems (threshold {threshold:.1%})")
            records.append(row)
    return pd.DataFrame(records), warnings


def write_csv(df: pd.DataFrame, path: Path) -> None:
    df.to_csv(path, index=False, encoding="utf-8-sig")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("--ready", required=True, type=Path, help="One poem per canonical_poem_id, date-verified analysis_ready_B.csv")
    p.add_argument("--outdir", required=True, type=Path)
    p.add_argument("--n", type=int, default=5000, help="Desired sample size without replacement")
    p.add_argument("--seed", type=int, default=1798)
    p.add_argument("--mode", choices=["proportional", "balanced", "partially-balanced"],
                   default="partially-balanced")
    p.add_argument("--balance-share", type=float, default=0.5,
                   help="For partially-balanced only: equal-decade component, from 0 (proportional) to 1 (balanced)")
    p.add_argument("--min-per-stratum", type=int, default=1,
                   help="Floor for observed strata; capped at their population counts")
    p.add_argument("--early-period", choices=["separate", "merge-1800s"], default="separate",
                   help="1798-99 as its own short stratum, or merge into 1798-1809 for sampling only")
    p.add_argument("--max-poems-per-author", type=int, default=0,
                   help="OPTIONAL CAP: truncates frame; disables full-population inference weights")
    p.add_argument("--concentration-threshold", type=float, default=0.20,
                   help="Warn when largest author supplies more than this share in any sampled stratum")
    p.add_argument("--allow-empty-strata", action="store_true",
                   help="Allow --min-per-stratum=0 and some periods with no selected poems")
    args = p.parse_args(argv)
    if args.n <= 0:
        p.error("--n must be positive")
    if args.max_poems_per_author < 0:
        p.error("--max-poems-per-author must be >= 0")
    if not 0 <= args.balance_share <= 1:
        p.error("--balance-share must be in [0,1]")
    if not 0 < args.concentration_threshold <= 1:
        p.error("--concentration-threshold must be in (0,1]")
    if args.min_per_stratum < 0:
        p.error("--min-per-stratum must be >= 0")
    try:
        population = load_and_validate(args.ready, args.early_period)
        frame, excluded = cap_author_frame(population, args.max_poems_per_author, args.seed)
        frame = frame.sort_values("canonical_poem_id", kind="stable").reset_index(drop=True)
        capped = bool(args.max_poems_per_author)
        target = min(args.n, len(frame))
        counts = frame.groupby("sampling_period", sort=True).size()
        share = {"proportional":0.0,"balanced":1.0,"partially-balanced":args.balance_share}[args.mode]
        quota = allocate_quotas(counts, target, share, args.min_per_stratum)
        if (quota.eq(0)).any() and not args.allow_empty_strata:
            raise ValueError("At least one observed stratum has zero selected poems. "
                             "Increase --n, set --min-per-stratum 1, or explicitly --allow-empty-strata")
        sample = draw_by_period(frame, quota, args.seed)
        sample = add_sampling_metadata(sample, quota, counts, capped)
        frame = add_sampling_metadata(frame, quota, counts, capped)
        selected_ids = set(sample.canonical_poem_id)
        frame["selected_for_sample"] = frame.canonical_poem_id.isin(selected_ids)
        population["in_sampling_frame"] = population.canonical_poem_id.isin(set(frame.canonical_poem_id))
        population["selected_for_sample"] = population.canonical_poem_id.isin(selected_ids)
        population["frame_exclusion_reason"] = population.in_sampling_frame.map(lambda yes: "" if yes else "author_cap")
        audit = stratum_report(population, frame, sample, quota, share, capped)
        author_report = category_report(population, frame, sample, "sampling_author")
        country_report = category_report(population, frame, sample, "sampling_country")
        length_report = category_report(population, frame, sample, "length_band")
        source_report = category_report(population, frame, sample, "sampling_source")
        form_report = category_report(population, frame, sample, "sampling_form")
        concentration_report, warnings = concentration(population, frame, sample, args.concentration_threshold)
        if target < args.n:
            warnings.insert(0, f"Only {len(frame)} eligible frame poems for requested {args.n}: sampled all without replacement")
        if capped:
            warnings.insert(0, "Author cap changes the sampling frame: unconditional inclusion probabilities / weights for the original eligible population are withheld")
        if (quota.eq(0)).any():
            warnings.append("One or more strata have zero selected poems: their population mean cannot be estimated from this sample")
        # Note: a partially balanced sample is not self-weighting across periods.
        outputs = Path(args.outdir)
        outputs.mkdir(parents=True, exist_ok=True)
        write_csv(population, outputs/"eligible_population.csv")
        write_csv(frame, outputs/"sampling_frame.csv")
        write_csv(excluded, outputs/"author_cap_excluded.csv")
        sample_name = f"sample_{len(sample)}.csv"
        write_csv(sample, outputs/sample_name)
        write_csv(audit, outputs/"sampling_report.csv")
        write_csv(author_report, outputs/"sampling_author_report.csv")
        write_csv(country_report, outputs/"sampling_country_report.csv")
        write_csv(length_report, outputs/"sampling_length_report.csv")
        write_csv(source_report, outputs/"sampling_source_report.csv")
        write_csv(form_report, outputs/"sampling_form_report.csv")
        write_csv(concentration_report, outputs/"author_concentration_by_period.csv")
        checks = {
            "population_canonical_ids_unique":bool(population.canonical_poem_id.is_unique),
            "sample_canonical_ids_unique":bool(sample.canonical_poem_id.is_unique),
            "sample_subset_of_sampling_frame":selected_ids.issubset(set(frame.canonical_poem_id)),
            "stratum_quotas_met":all(int(audit.loc[audit.sampling_period==k, "selected_poems"].iloc[0])==int(v) for k,v in quota.items()),
            "counts_conserved":len(population)==len(frame)+len(excluded),
            "all_dates_in_range":bool(population.year.between(START_YEAR,END_YEAR).all()),
            "all_sampled_strata_covered":bool((quota>0).all()),
            "conditional_weights_reconstruct_frame":bool(all(
                math.isclose(float(group.sampling_weight_conditional.sum()),float(counts.loc[k]),rel_tol=1e-9)
                for k,group in sample.groupby("sampling_period")
            )),
            "unconditional_weights_available":not capped,
            "warnings":warnings,
        }
        config = {
            "pipeline_stage":"06_sample.py", "algorithm":"stratified_simple_random_without_replacement_v2",
            "source":str(args.ready),"source_sha256":digest(args.ready),
            "year_range":[START_YEAR,END_YEAR],"requested_n":args.n,
            "eligible_population_n":len(population),"sampling_frame_n":len(frame),
            "selected_n":len(sample),"sample_file":sample_name,"seed":args.seed,
            "mode":args.mode,"balance_share_effective":share,
            "min_per_stratum":args.min_per_stratum,"early_period":args.early_period,
            "max_poems_per_author":args.max_poems_per_author,
            "author_cap_excluded_n":len(excluded),"weights_target":"eligible_population" if not capped else "capped_sampling_frame_only",
            "concentration_threshold":args.concentration_threshold,
            "period_quotas":{str(k):int(v) for k,v in quota.items()},
            "python":platform.python_version(),"pandas":pd.__version__,
        }
        (outputs/"sampling_checks.json").write_text(json.dumps(checks,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        (outputs/"sampling_config.json").write_text(json.dumps(config,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        print(f"Sampled {len(sample)} / {len(frame)} frame poems from {len(population)} eligible poems "
              f"(seed={args.seed}, mode={args.mode}, equal-share={share:.2f})")
        print(f"Wrote {outputs/sample_name} and reports to {outputs}")
        for msg in warnings:
            print("WARNING:",msg,file=sys.stderr)
        return 0
    except (ValueError, OSError, KeyError, AssertionError) as exc:
        print(f"ERROR: {exc}",file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
