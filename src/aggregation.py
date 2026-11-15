"""Compatibility raw pattern aggregation, separate from historical estimands."""
import json
import numpy as np
import pandas as pd


def aggregate_pattern_trends(assignments_df, taxonomy, thresholds, macro_ids, macro_titles):
    """Raw sample pattern summaries; typed admission families remain separate."""
    decadal_trends_df = pd.DataFrame()
    substantive_theme_trends_df = pd.DataFrame()
    subject_motif_and_style_trends_df = pd.DataFrame()
    hist_records = []
    admitted_theme_trends_df = pd.DataFrame()
    provisional_theme_trends_df = pd.DataFrame()
    motif_form_style_trends_df = pd.DataFrame()

    if "decade" in assignments_df.columns and assignments_df["decade"].notna().any():
        trend_records = []
        admitted_trend_records = []
        provisional_trend_records = []
        motif_style_trend_records = []

        admitted_theme_titles = [
            taxonomy.macro_pillars[m].title for m in macro_ids
            if taxonomy.macro_pillars[m].evidence_dossier.get("admission_decision") == "admitted_literary_theme"
        ]
        provisional_theme_titles = [
            taxonomy.macro_pillars[m].title for m in macro_ids
            if taxonomy.macro_pillars[m].evidence_dossier.get("admission_decision") == "provisional_literary_theme"
        ]
        motif_style_titles = [
            taxonomy.macro_pillars[m].title for m in macro_ids
            if taxonomy.macro_pillars[m].evidence_dossier.get("admission_decision") in (
                "admitted_subject_motif", "admitted_stylistic_convention", "admitted_poetic_form",
                "provisional_subject_motif", "provisional_stylistic_convention", "provisional_poetic_form"
            )
        ]

        for dec, d_df in assignments_df.groupby("decade"):
            row_dict = {"decade": dec, "sample_size": len(d_df)}
            for m_id, m_title in enumerate(macro_titles):
                tau_conf = thresholds[m_id].tau_confident
                col_active = [
                    json.loads(s).get(m_title, 0.0) >= tau_conf
                    for s in d_df["all_macro_scores_json"]
                ]
                pct = (sum(col_active) / len(d_df)) * 100.0 if len(d_df) > 0 else 0.0
                row_dict[m_title] = round(pct, 2)
            trend_records.append(row_dict)

            if admitted_theme_titles:
                t_row = {"decade": dec, "sample_size": len(d_df)}
                for m_title in admitted_theme_titles:
                    m_id = macro_titles.index(m_title)
                    tau_conf = thresholds[m_id].tau_confident
                    col_active = [json.loads(s).get(m_title, 0.0) >= tau_conf for s in d_df["all_macro_scores_json"]]
                    t_row[m_title] = round((sum(col_active) / len(d_df)) * 100.0, 2) if len(d_df) > 0 else 0.0
                admitted_trend_records.append(t_row)

            if provisional_theme_titles:
                p_row = {"decade": dec, "sample_size": len(d_df)}
                for m_title in provisional_theme_titles:
                    m_id = macro_titles.index(m_title)
                    tau_conf = thresholds[m_id].tau_confident
                    col_active = [json.loads(s).get(m_title, 0.0) >= tau_conf for s in d_df["all_macro_scores_json"]]
                    p_row[m_title] = round((sum(col_active) / len(d_df)) * 100.0, 2) if len(d_df) > 0 else 0.0
                provisional_trend_records.append(p_row)

            if motif_style_titles:
                m_row = {"decade": dec, "sample_size": len(d_df)}
                for m_title in motif_style_titles:
                    m_id = macro_titles.index(m_title)
                    tau_conf = thresholds[m_id].tau_confident
                    col_active = [json.loads(s).get(m_title, 0.0) >= tau_conf for s in d_df["all_macro_scores_json"]]
                    m_row[m_title] = round((sum(col_active) / len(d_df)) * 100.0, 2) if len(d_df) > 0 else 0.0
                motif_style_trend_records.append(m_row)

        decadal_trends_df = pd.DataFrame(trend_records).set_index("decade")
        if admitted_trend_records:
            admitted_theme_trends_df = pd.DataFrame(admitted_trend_records).set_index("decade")
            substantive_theme_trends_df = admitted_theme_trends_df
        if provisional_trend_records:
            provisional_theme_trends_df = pd.DataFrame(provisional_trend_records).set_index("decade")
        if motif_style_trend_records:
            motif_form_style_trends_df = pd.DataFrame(motif_style_trend_records).set_index("decade")
            subject_motif_and_style_trends_df = motif_form_style_trends_df

        # 7 Complementary Historical Measurements per Decade
        for dec, d_df in assignments_df.groupby("decade"):
            d_n = len(d_df)
            for m_id, m_title in enumerate(macro_titles):
                tau_conf = thresholds[m_id].tau_confident
                tau_tent = thresholds[m_id].tau_tentative

                scores_in_dec = [
                    json.loads(s).get(m_title, 0.0)
                    for s in d_df["all_macro_scores_json"]
                ]

                # 1. Confident prevalence
                conf_count = sum(s >= tau_conf for s in scores_in_dec)
                conf_pct = (conf_count / d_n) * 100.0 if d_n > 0 else 0.0

                # 2. Tentative prevalence
                tent_count = sum(s >= tau_tent for s in scores_in_dec)
                tent_pct = (tent_count / d_n) * 100.0 if d_n > 0 else 0.0

                # 3. Continuous mean affinity
                mean_aff = float(np.mean(scores_in_dec)) if scores_in_dec else 0.0

                # 4. Author-balanced prevalence
                poet_shares = []
                for poet, p_df in d_df.groupby("author"):
                    p_scores = [json.loads(s).get(m_title, 0.0) for s in p_df["all_macro_scores_json"]]
                    poet_shares.append(sum(s >= tau_conf for s in p_scores) / len(p_scores))
                author_bal_pct = float(np.mean(poet_shares) * 100.0) if poet_shares else 0.0

                # 5. Unassigned & Outlier shares in decade
                unassigned_share = float(np.mean(d_df["theme_assignment_status"] == "unassigned") * 100.0)
                outlier_share = float(np.mean(d_df["is_outlier"]) * 100.0) if "is_outlier" in d_df.columns else 0.0

                # 6. Secondary theme co-occurrence rate
                multi_share = float(np.mean(d_df["active_theme_count"] >= 2) * 100.0)

                hist_records.append({
                    "decade": dec,
                    "macro_pillar_id": m_id,
                    "macro_pillar_title": m_title,
                    "sample_size": d_n,
                    "confident_prevalence_pct": round(conf_pct, 2),
                    "tentative_prevalence_pct": round(tent_pct, 2),
                    "mean_affinity_continuous": round(mean_aff, 4),
                    "author_balanced_prevalence_pct": round(author_bal_pct, 2),
                    "theme_unassigned_share_pct": round(unassigned_share, 2),
                    "unclassified_share_pct": round(unassigned_share, 2),  # backward compatibility
                    "hdbscan_outlier_share_pct": round(outlier_share, 2),
                    "secondary_co_occurrence_pct": round(multi_share, 2),
                })

    historical_metrics_df = pd.DataFrame(hist_records)
    return (decadal_trends_df, substantive_theme_trends_df, subject_motif_and_style_trends_df,
            admitted_theme_trends_df, provisional_theme_trends_df, motif_form_style_trends_df, historical_metrics_df)
