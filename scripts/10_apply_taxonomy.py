#!/usr/bin/env python3
"""Apply the 60-topic taxonomy (1798–1929) to the 5,000-poem sample and BERTopic clusters.

Produces:
1. Two-topic extractions per poem (Primary & Secondary from T01..T60).
2. BERTopic cluster-to-taxonomy mapping with evidence & keywords.
3. Decadal trend tables across all 60 topics and the 10 overarching categories.
"""
from __future__ import annotations
import csv, json
from pathlib import Path
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

def main():
    root = Path(__file__).resolve().parent.parent
    sample_path = root / 'data/sample/sample_5000.csv'
    tax_path = root / 'manifests/taxonomy_60.csv'
    emb_path = root / 'data/topics/embeddings.npy'
    topics_dir = root / 'data/topics'
    trends_dir = root / 'data/trends'
    trends_dir.mkdir(parents=True, exist_ok=True)
    
    print("Loading data...")
    sample = pd.read_csv(sample_path, dtype=str, keep_default_na=False)
    taxonomy = pd.read_csv(tax_path)
    embeddings = np.load(emb_path)
    
    # 1. Embed taxonomy topics
    print("Embedding 60 taxonomy topics...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    tax_texts = [f"{row['topic_name']}: {row['description']}" for _, row in taxonomy.iterrows()]
    tax_embeddings = model.encode(tax_texts, normalize_embeddings=True)
    
    # 2. Compute similarity between all poems and 60 taxonomy topics
    print("Computing poem-topic similarity matrix...")
    sims = cosine_similarity(embeddings, tax_embeddings) # (5000, 60)
    
    # Softmax / L1 normalized probability distribution across 60 topics
    sims_clipped = np.clip(sims, 0.0, None)
    row_sums = sims_clipped.sum(axis=1, keepdims=True)
    scores = np.where(row_sums > 0, sims_clipped / row_sums, 1.0 / 60)
    
    # 3. Two-topic extraction per poem
    print("Extracting primary and secondary topics per poem...")
    top_indices = np.argsort(sims, axis=1)
    primary_idx = top_indices[:, -1]
    secondary_idx = top_indices[:, -2]
    
    records = []
    for i in range(len(sample)):
        p1 = primary_idx[i]
        p2 = secondary_idx[i]
        records.append({
            'canonical_poem_id': sample.iloc[i]['canonical_poem_id'],
            'poet': sample.iloc[i]['poet'],
            'poem_title': sample.iloc[i]['poem_title'],
            'canonical_first_publication_year': sample.iloc[i]['canonical_first_publication_year'],
            'decade': sample.iloc[i]['decade'],
            'primary_topic_id': taxonomy.iloc[p1]['topic_id'],
            'primary_topic_name': taxonomy.iloc[p1]['topic_name'],
            'primary_category': taxonomy.iloc[p1]['category_name'],
            'primary_label': taxonomy.iloc[p1]['taxonomy_label'],
            'primary_sim': round(float(sims[i, p1]), 4),
            'primary_norm_score': round(float(scores[i, p1]), 4),
            'secondary_topic_id': taxonomy.iloc[p2]['topic_id'],
            'secondary_topic_name': taxonomy.iloc[p2]['topic_name'],
            'secondary_category': taxonomy.iloc[p2]['category_name'],
            'secondary_label': taxonomy.iloc[p2]['taxonomy_label'],
            'secondary_sim': round(float(sims[i, p2]), 4),
            'secondary_norm_score': round(float(scores[i, p2]), 4)
        })
    df_two_topics = pd.DataFrame(records)
    df_two_topics.to_csv(topics_dir / 'taxonomy_top_two_topics.csv', index=False)
    print(f"Saved {len(df_two_topics)} two-topic extractions to {topics_dir / 'taxonomy_top_two_topics.csv'}")
    
    # 4. Save long score matrix (5000 x 60 = 300,000 rows)
    long_scores = []
    for i in range(len(sample)):
        cid = sample.iloc[i]['canonical_poem_id']
        dec = int(sample.iloc[i]['decade'])
        for j in range(60):
            long_scores.append({
                'canonical_poem_id': cid,
                'decade': dec,
                'topic_id': taxonomy.iloc[j]['topic_id'],
                'category_num': int(taxonomy.iloc[j]['category_num']),
                'category_name': taxonomy.iloc[j]['category_name'],
                'topic_name': taxonomy.iloc[j]['topic_name'],
                'taxonomy_label': taxonomy.iloc[j]['taxonomy_label'],
                'raw_cosine_sim': float(sims[i, j]),
                'norm_score': float(scores[i, j])
            })
    df_long = pd.DataFrame(long_scores)
    df_long.to_csv(topics_dir / 'taxonomy_scores_long.csv', index=False)
    print(f"Saved {len(df_long)} topic score rows to {topics_dir / 'taxonomy_scores_long.csv'}")
    
    # 5. Compute decadal trends for all 60 taxonomy topics
    print("Aggregating 60-topic decadal trends...")
    tax_dec = df_long.groupby(['topic_id', 'taxonomy_label', 'category_name', 'decade'])['norm_score'].mean().reset_index()
    tax_pivot = tax_dec.pivot(index=['topic_id', 'taxonomy_label', 'category_name'], columns='decade', values='norm_score').reset_index()
    tax_pivot.to_csv(trends_dir / 'taxonomy_60_trends_by_decade.csv', index=False)
    
    # 6. Compute decadal trends for 10 overarching categories
    print("Aggregating 10-category decadal trends...")
    cat_long = df_long.groupby(['canonical_poem_id', 'decade', 'category_name'])['norm_score'].sum().reset_index()
    cat_dec = cat_long.groupby(['category_name', 'decade'])['norm_score'].mean().reset_index()
    cat_pivot = cat_dec.pivot(index='category_name', columns='decade', values='norm_score').reset_index()
    cat_pivot.to_csv(trends_dir / 'taxonomy_categories_by_decade.csv', index=False)
    
    # 7. Map unsupervised BERTopic clusters to the 60 taxonomy topics
    print("Mapping BERTopic clusters to taxonomy...")
    topic_desc = pd.read_csv(topics_dir / 'topic_descriptions.csv')
    bertopic_map = []
    
    # Load bertopic model to get cluster centroid embeddings
    from bertopic import BERTopic
    topic_model = BERTopic.load(str(topics_dir / 'bertopic_model'))
    cluster_embs = topic_model.topic_embeddings_[1:] # topics 0..18
    cluster_tax_sims = cosine_similarity(cluster_embs, tax_embeddings) # (19, 60)
    
    for c_id in range(len(cluster_embs)):
        best_tax_idx = np.argsort(cluster_tax_sims[c_id])[::-1][:3]
        best_t = taxonomy.iloc[best_tax_idx[0]]
        second_t = taxonomy.iloc[best_tax_idx[1]]
        desc_row = topic_desc[topic_desc['Topic'] == c_id].iloc[0]
        bertopic_map.append({
            'bertopic_id': c_id,
            'bertopic_name': desc_row['CustomName'],
            'poem_count': desc_row['Count'],
            'primary_taxonomy_id': best_t['topic_id'],
            'primary_taxonomy_label': best_t['taxonomy_label'],
            'primary_category': best_t['category_name'],
            'similarity_score': round(float(cluster_tax_sims[c_id, best_tax_idx[0]]), 4),
            'secondary_taxonomy_label': second_t['taxonomy_label'],
            'secondary_similarity': round(float(cluster_tax_sims[c_id, best_tax_idx[1]]), 4)
        })
    df_map = pd.DataFrame(bertopic_map)
    df_map.to_csv(topics_dir / 'bertopic_to_taxonomy_mapping.csv', index=False)
    print(f"Saved BERTopic cluster-to-taxonomy mapping to {topics_dir / 'bertopic_to_taxonomy_mapping.csv'}")
    print("Done!")

if __name__ == '__main__':
    main()
