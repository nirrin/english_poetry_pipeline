#!/usr/bin/env python3
"""Unsupervised discovery of ~60 granular literary topics from the 5,000-poem sample.

Pipeline:
1. UMAP (10 components, 10 neighbors, cosine metric)
2. HDBSCAN leaf clustering (min_cluster_size=15, min_samples=2)
3. Refined poetic stopwords & BM25 c-TF-IDF
4. Hierarchical topic reduction to nr_topics=60
5. Outlier reduction so all 5,000 poems are categorized
6. Zero-shot inductive LLM synthesis (Llama 3 / OpenAI) without pre-set candidate lists
7. Two-topic extraction (Primary & Secondary) for every poem
8. Decadal trends aggregation across 1790s–1920s
"""
from __future__ import annotations
import argparse, json, os, re, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.feature_extraction import text
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from sentence_transformers import SentenceTransformer
from umap import UMAP
from hdbscan import HDBSCAN
from openai import OpenAI

def clean_llm_label(text: str) -> str:
    """Extract clean strictly 1-word label from LLM output, removing chat preamble."""
    clean = re.sub(r'.*topic:\s*', '', text, flags=re.I).strip().strip('"\'*#')
    for line in clean.splitlines():
        line = line.strip().strip('"\'*#')
        if line and not any(w in line.lower() for w in ['based on', 'excerpts', 'here are', 'following', 'i would', 'assign', 'cluster', 'keywords']):
            cleaned = re.sub(r'^\d+[\.\)]\s*', '', line).strip().strip('"\'*#')
            words = re.findall(r'[A-Za-z]+', cleaned)
            if words:
                return words[0].capitalize()
    words = re.findall(r'[A-Za-z]+', clean)
    return words[0].capitalize() if words else 'Lyric'

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sample', default='data/sample/sample_5000.csv', help='Path to sample CSV')
    p.add_argument('--outdir', default='data/topics', help='Output directory for topics')
    p.add_argument('--trends-outdir', default='data/trends', help='Output directory for trends')
    p.add_argument('--nr-topics', type=int, default=60, help='Target number of discovered topics')
    p.add_argument('--seed', type=int, default=1798)
    p.add_argument('--llm-backend', choices=['ollama', 'openai'], default='ollama')
    p.add_argument('--llm-model', default='llama3')
    p.add_argument('--llm-base-url', default='http://localhost:11434/v1')
    p.add_argument('--llm-api-key', default='')
    args = p.parse_args()
    
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    trends_out = Path(args.trends_outdir)
    trends_out.mkdir(parents=True, exist_ok=True)
    
    print(f"Loading sample from {args.sample}...")
    df = pd.read_csv(args.sample, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    assert df['canonical_poem_id'].is_unique, 'canonical_poem_id must be unique'
    docs = df['poem_text'].tolist()
    
    # 1. Load / cache embeddings
    emb_path = out / 'embeddings.npy'
    if emb_path.exists():
        print(f"Loading cached embeddings from {emb_path}...")
        embeddings = np.load(emb_path)
    else:
        print("Computing embeddings with all-MiniLM-L6-v2...")
        model = SentenceTransformer('all-MiniLM-L6-v2')
        embeddings = model.encode(docs, show_progress_bar=True, normalize_embeddings=True)
        np.save(emb_path, embeddings)
        print(f"Saved embeddings to {emb_path}")
        
    # 2. Poetic stopwords & BM25 vectorizer
    poetic_stopwords = [
        # Archaic pronouns and verbs
        'thee', 'thou', 'thy', 'thine', 'ye', 'hath', 'doth', 'shall', 'shalt',
        'wilt', 'art', 'wert', 'didst', 'mayst', 'upon', 'unto', 'thus', 'yet',
        'tis', 'twas', 'twill', 'o', 'oh', 'ah', 'ha', 'lo', 'said', 'say',
        'came', 'come', 'went', 'see', 'saw', 'like', 'one', 'two', 'many',
        'well', 'now', 'then', 'would', 'could', 'should', 'might', 'must',
        'whose', 'whom', 'where', 'whence', 'whither', 'ever', 'never', 'still',
        # Dialect phonetic tokens
        'de', 'dat', 'dey', 'fu', 'tew', 'thet', 'thar',
        # Bibliographic / editorial tokens
        'gutenberg', 'project', 'ebook', 'vol', '16mo', 'pp', 'illus', 'footnote',
        'ed', 'edition', 'mr', 'mrs', 'ms', 'dr',
        # Common high-frequency generic poetic nouns/adjectives
        'heart', 'life', 'eyes', 'soul', 'world', 'earth', 'day', 'days', 'time',
        'man', 'men', 'sweet', 'good', 'great', 'little', 'old', 'new', 'long'
    ]
    stop_words = sorted(list(text.ENGLISH_STOP_WORDS.union(poetic_stopwords)))
    vectorizer_model = CountVectorizer(stop_words=stop_words, ngram_range=(1, 2), min_df=1)
    ctfidf_model = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)
    
    # 3. High-resolution UMAP & HDBSCAN Leaf Clustering
    print("Initializing high-resolution UMAP (10 neighbors, 10 components)...")
    umap_model = UMAP(n_neighbors=10, n_components=10, min_dist=0.0, metric='cosine', random_state=args.seed)
    hdbscan_model = HDBSCAN(min_cluster_size=15, min_samples=2, cluster_selection_method='leaf', metric='euclidean', prediction_data=True)
    
    # 4. Fit BERTopic with target nr_topics=60
    print(f"Fitting BERTopic (target nr_topics={args.nr_topics})...")
    topic_model = BERTopic(
        embedding_model='all-MiniLM-L6-v2',
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
        nr_topics=args.nr_topics,
        calculate_probabilities=False,
        verbose=True
    )
    topics, _ = topic_model.fit_transform(docs, embeddings=embeddings)
    
    # 5. Outlier Reduction
    if -1 in topics:
        print(f"Reassigning {(np.array(topics) == -1).sum()} outlier poems to nearest semantic clusters...")
        new_topics = topic_model.reduce_outliers(docs, topics, strategy='embeddings', embeddings=embeddings)
        topic_model.update_topics(docs, topics=new_topics, vectorizer_model=vectorizer_model, ctfidf_model=ctfidf_model)
        topics = new_topics
        
    df['assigned_topic'] = topics
    df[['canonical_poem_id', 'assigned_topic']].to_csv(out / 'discovered_assigned_topics.csv', index=False)
    
    # 6. LLM Inductive Title Synthesis (No pre-set candidate list)
    print("Inducing descriptive literary titles for all discovered topics via LLM...")
    api_key = args.llm_api_key or os.environ.get('OPENAI_API_KEY', 'ollama')
    base_url = args.llm_base_url if args.llm_backend == 'ollama' else None
    client = OpenAI(base_url=base_url, api_key=api_key)
    
    ordered_topics = sorted([t for t in topic_model.get_topics().keys() if t != -1])
    n_topics = len(ordered_topics)
    print(f"Found {n_topics} active discovered topics.")
    
    feature_names = topic_model.vectorizer_model.get_feature_names_out()
    discovered_records = []
    used_titles = set()
    
    for t_id in ordered_topics:
        # Extract top 12 keywords
        row = topic_model.c_tf_idf_[t_id].toarray().flatten()
        top_indices = np.argsort(row)[::-1][:15]
        top_words = [feature_names[i] for i in top_indices if row[i] > 0][:12]
        
        # Extract 2 sample excerpts
        cluster_docs = [docs[idx] for idx, top in enumerate(topics) if top == t_id]
        sample_snippets = []
        for d in cluster_docs[:2]:
            lines = [l.strip() for l in d.splitlines() if l.strip()]
            snippet = " / ".join(lines[:4])
            if len(snippet) > 150:
                snippet = snippet[:147] + "..."
            sample_snippets.append(snippet)
        repr_text = "\n".join([f"- {s}" for s in sample_snippets])
        
        uniq_clause = ""
        if used_titles:
            uniq_clause = f"\n7. Uniqueness: Do NOT reuse any of these already assigned words: {', '.join(sorted(used_titles))}."
            
        system_prompt = (
            "You are an expert literary scholar of English poetry (1798–1929).\n"
            "Your role is to formulate precise, scholarly thematic labels for unsupervised poem clusters.\n\n"
            "Style Guidelines:\n"
            "1. Length: STRICTLY 1 word only. Exactly one single abstract, evocative noun or concept.\n"
            "   Examples: Romance, Solitude, Melancholy, Warfare, Slavery, Maritime, Landscape, Mythology, Childhood, Ethics, Faith, Heroism, Wilderness, Elegy.\n"
            "2. NO Compound Phrases: NEVER use 'and', hyphens, or multi-word titles. Output exactly 1 word.\n"
            "3. NO Author Names: NEVER include names of poets (e.g., do NOT use 'Shelley', 'Keats', 'Wordsworth', etc.).\n"
            "4. NO Character/Proper Names: Abstract characters into their broader thematic concept.\n"
            "5. Capitalization: Title Case (single capitalized word).\n"
            f"6. Strict Output: Output ONLY the 1-word label in the exact format: 'topic: <Word>'. No punctuation, no extra words, no explanations.{uniq_clause}"
        )
        
        user_prompt = (
            f"Top keywords for this cluster:\n{', '.join(top_words)}\n\n"
            f"Representative excerpts:\n{repr_text}\n\n"
            "Task: Induce the single most descriptive 1-word scholarly thematic label for this cluster.\n\n"
            "topic:"
        )

        try:
            resp = client.chat.completions.create(
                model=args.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                stop=["\n"]
            )
            raw_content = resp.choices[0].message.content.strip()
            clean_title = clean_llm_label(raw_content)
            
            # Disambiguate if already used
            if clean_title in used_titles:
                retry_user = (
                    f"The word '{clean_title}' is already assigned. Provide an alternative, distinct 1-word label for this cluster:\n"
                    f"Keywords: {', '.join(top_words[:8])}\n"
                    f"Excerpts: {repr_text}\n\n"
                    "topic:"
                )
                resp2 = client.chat.completions.create(
                    model=args.llm_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": retry_user}
                    ],
                    stop=["\n"]
                )
                cand = clean_llm_label(resp2.choices[0].message.content.strip())
                if cand not in used_titles:
                    clean_title = cand
        except Exception as e:
            print(f"Warning: LLM generation error on topic {t_id}: {e}")
            clean_title = "Verse"

        # Final fallback keyword disambiguation if duplicate persists
        if clean_title in used_titles:
            for kw in top_words:
                kw_word = re.findall(r'[A-Za-z]+', kw)
                if kw_word:
                    cand = kw_word[0].capitalize()
                    if cand not in used_titles and len(cand) >= 3 and cand.lower() not in ['th', 'er', 've', 'ain']:
                        clean_title = cand
                        break
                        
        used_titles.add(clean_title)
            
        full_name = f"{t_id}_{clean_title}"
        cluster_size = len(cluster_docs)
        top_poets = df[df['assigned_topic'] == t_id]['poet'].value_counts().head(3).to_dict()
        poet_str = ", ".join([f"{k} ({v})" for k, v in top_poets.items()])
        
        discovered_records.append({
            'topic_id': t_id,
            'discovered_name': full_name,
            'topic_title': clean_title,
            'poem_count': cluster_size,
            'sample_share_pct': round((cluster_size / len(df)) * 100, 2),
            'top_keywords': ", ".join(top_words),
            'top_poets': poet_str
        })
        print(f"Topic {t_id:2d}: {clean_title:<36} (N={cluster_size:4d}, {cluster_size/50:.1f}%)")
        time.sleep(0.05)
        
    df_discovered = pd.DataFrame(discovered_records)
    df_discovered.to_csv(out / 'discovered_60_topics.csv', index=False)
    print(f"Saved discovered topics to {out / 'discovered_60_topics.csv'}")
    
    # 7. Document-Topic Distributions & Two-Topic Extraction per poem
    print("Computing continuous document-topic distributions across all 60 discovered topics...")
    # topic_embeddings_[1:] maps to topics 0..N-1 when row 0 is topic -1
    topic_embs = topic_model.topic_embeddings_[1:] if len(topic_model.topic_embeddings_) > len(ordered_topics) else topic_model.topic_embeddings_
    sims = cosine_similarity(embeddings, topic_embs)
    sims_clipped = np.clip(sims, 0.0, None)
    row_sums = sims_clipped.sum(axis=1, keepdims=True)
    norm_scores = np.where(row_sums > 0, sims_clipped / row_sums, 1.0 / n_topics)
    
    # Primary & Secondary topics per poem
    top_indices = np.argsort(sims, axis=1)
    primary_idx = top_indices[:, -1]
    secondary_idx = top_indices[:, -2]
    
    name_map = dict(zip(df_discovered['topic_id'], df_discovered['topic_title']))
    
    two_topic_rows = []
    long_rows = []
    
    for i in range(len(df)):
        cid = df.iloc[i]['canonical_poem_id']
        poet = df.iloc[i]['poet']
        title = df.iloc[i]['poem_title']
        year = int(df.iloc[i]['canonical_first_publication_year'])
        decade = int(df.iloc[i]['decade'])
        
        p1 = primary_idx[i]
        p2 = secondary_idx[i]
        
        two_topic_rows.append({
            'canonical_poem_id': cid,
            'poet': poet,
            'poem_title': title,
            'canonical_first_publication_year': year,
            'decade': decade,
            'primary_topic_id': p1,
            'primary_topic_name': name_map[p1],
            'primary_score': round(float(norm_scores[i, p1]), 4),
            'secondary_topic_id': p2,
            'secondary_topic_name': name_map[p2],
            'secondary_score': round(float(norm_scores[i, p2]), 4)
        })
        
        for j in range(n_topics):
            long_rows.append({
                'canonical_poem_id': cid,
                'decade': decade,
                'topic_id': j,
                'topic_name': name_map[j],
                'approx_topic_score': float(norm_scores[i, j])
            })
            
    df_two = pd.DataFrame(two_topic_rows)
    df_two.to_csv(out / 'discovered_top_two_topics.csv', index=False)
    print(f"Saved two-topic extractions to {out / 'discovered_top_two_topics.csv'}")
    
    df_long = pd.DataFrame(long_rows)
    df_long.to_csv(out / 'discovered_scores_long.csv', index=False)
    print(f"Saved long score matrix to {out / 'discovered_scores_long.csv'}")
    
    # 8. Decadal Trend Aggregation
    print("Aggregating decadal trends for all 60 discovered topics...")
    dec_trends = df_long.groupby(['topic_id', 'topic_name', 'decade'])['approx_topic_score'].mean().reset_index()
    dec_pivot = dec_trends.pivot(index=['topic_id', 'topic_name'], columns='decade', values='approx_topic_score').reset_index()
    dec_pivot.to_csv(trends_out / 'discovered_60_trends_by_decade.csv', index=False)
    print(f"Saved decadal trends to {trends_out / 'discovered_60_trends_by_decade.csv'}")
    
    # Save candidate labels JSON
    candidate_labels = [f"{r['topic_id']}_{r['topic_title']}" for _, r in df_discovered.iterrows()]
    (out / 'candidate_labels.json').write_text(json.dumps(candidate_labels, indent=2), encoding='utf-8')
    
    print("\nALL TASKS COMPLETED SUCCESSFULLY!")

if __name__ == '__main__':
    main()
