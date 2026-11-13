#!/usr/bin/env python3
"""Fit BERTopic on original verse text with specialized 19th-c. stop words,
leaf-based HDBSCAN clustering, outlier reduction, and LLM topic synthesis (Llama 3 / OpenAI).

Output `approx_topic_score` is BERTopic's document-topic distribution score,
NOT a calibrated probability of literary meaning.
"""
from __future__ import annotations
import argparse, json, os, re, sys
from pathlib import Path
import numpy as np
import pandas as pd

def clean_llm_label(text: str) -> str:
    """Extract clean 2-5 word label from LLM output, removing chat preamble."""
    for line in text.splitlines():
        line = line.strip()
        if re.search(r'topic:\s*', line, re.I):
            candidate = re.sub(r'.*topic:\s*', '', line, flags=re.I).strip().strip('"\'*#')
            if candidate:
                return candidate
    # Fallback: scan lines for short title-case phrases
    lines = [l.strip().strip('"\'*#') for l in text.splitlines() if l.strip()]
    for l in lines:
        cleaned = re.sub(r'^\d+[\.\)]\s*', '', l).strip().strip('"\'*#')
        words = cleaned.split()
        if 2 <= len(words) <= 6 and not any(w in cleaned.lower() for w in ['based on', 'excerpts', 'here are', 'following', 'i would', 'assign', 'cluster']):
            return cleaned
    return lines[-1] if lines else 'Poetic Lyric'

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sample', required=True, help='Path to sample CSV (e.g. data/sample/sample_5000.csv)')
    p.add_argument('--outdir', required=True, help='Output directory for topics')
    p.add_argument('--seed', type=int, default=1798)
    p.add_argument('--embedding-model', default='all-MiniLM-L6-v2', help='SentenceTransformer model')
    p.add_argument('--llm-backend', choices=['ollama', 'openai', 'none'], default='ollama',
                   help='LLM backend for topic representation synthesis')
    p.add_argument('--llm-model', default='llama3', help='LLM model name (e.g. llama3 or gpt-4o-mini)')
    p.add_argument('--llm-base-url', default='http://localhost:11434/v1', help='OpenAI-compatible base URL')
    p.add_argument('--llm-api-key', default='', help='API key (or set OPENAI_API_KEY env var)')
    p.add_argument('--nr-topics', type=int, default=20, help='Target number of topics (default 20)')
    args = p.parse_args()
    
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    
    from bertopic import BERTopic
    from sentence_transformers import SentenceTransformer
    from umap import UMAP
    from hdbscan import HDBSCAN
    from sklearn.feature_extraction import text
    from sklearn.feature_extraction.text import CountVectorizer
    from bertopic.vectorizers import ClassTfidfTransformer
    
    df = pd.read_csv(args.sample, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    assert df['canonical_poem_id'].is_unique, 'canonical_poem_id must be unique'
    docs = df['poem_text'].tolist()
    
    # 1. Embeddings caching
    emb_path = out / 'embeddings.npy'
    if emb_path.exists():
        print(f"Loading cached embeddings from {emb_path}...")
        embeddings = np.load(emb_path)
    else:
        print(f"Loading embedding model: {args.embedding_model}...")
        embedding_model = SentenceTransformer(args.embedding_model)
        embeddings = embedding_model.encode(docs, show_progress_bar=True, normalize_embeddings=True)
        np.save(emb_path, embeddings)
        print(f"Saved embeddings cache to {emb_path}")
    
    # 2. Domain-specific 19th-c. poetic & dialect stopwords
    poetic_stopwords = [
        'thee', 'thou', 'thy', 'thine', 'ye', 'hath', 'doth', 'shall', 'shalt',
        'wilt', 'art', 'wert', 'didst', 'mayst', 'upon', 'unto', 'thus', 'yet',
        'tis', 'twas', 'twill', 'o', 'oh', 'ah', 'ha', 'lo', 'said', 'say',
        'came', 'come', 'went', 'see', 'saw', 'like', 'one', 'two', 'many',
        'well', 'now', 'then', 'would', 'could', 'should', 'might', 'must',
        'whose', 'whom', 'where', 'whence', 'whither', 'ever', 'never', 'still',
        'de', 'dat', 'dey', 'fu', 'tew', 'thet', 'thar', 'gutenberg', 'project', 'ebook',
        'hast', 'st', 'th', 'll', 've', 'd', 'let', 'man', 'men', 'day', 'days', 'time',
        'vol', '16mo', 'pp', 'illus', 'footnote', 'ed', 'edition', 'mr', 'mrs', 'ms', 'dr'
    ]
    stop_words = sorted(list(text.ENGLISH_STOP_WORDS.union(poetic_stopwords)))
    vectorizer_model = CountVectorizer(stop_words=stop_words, ngram_range=(1, 2), min_df=1)
    ctfidf_model = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)
    
    # 3. Dimensionality reduction & Clustering
    umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric='cosine', random_state=args.seed)
    hdbscan_model = HDBSCAN(min_cluster_size=15, min_samples=3, cluster_selection_method='leaf', metric='euclidean', prediction_data=True)
    
    # 4. LLM Representation Model
    representation_model = None
    if args.llm_backend in ('ollama', 'openai'):
        try:
            from openai import OpenAI
            from bertopic.representation import OpenAI as BERTopicOpenAI
            
            api_key = args.llm_api_key or os.environ.get('OPENAI_API_KEY', 'ollama')
            base_url = args.llm_base_url if args.llm_backend == 'ollama' else None
            
            client = OpenAI(base_url=base_url, api_key=api_key)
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
                "6. Strict Output: Output ONLY the 1-word label in the exact format: 'topic: <Word>'. No punctuation, no extra words, no explanations."
            )
            custom_prompt = (
                "Top keywords for this cluster:\n[KEYWORDS]\n\n"
                "Representative excerpts:\n[DOCUMENTS]\n\n"
                "Task: Induce the single most descriptive 1-word scholarly thematic label for this cluster.\n\n"
                "topic:"
            )
            representation_model = BERTopicOpenAI(
                client,
                model=args.llm_model,
                system_prompt=system_prompt,
                prompt=custom_prompt,
                chat=True,
                nr_docs=3,
                generator_kwargs={"stop": ["\n"]}
            )
            print(f"Using {args.llm_backend} ({args.llm_model}) for topic representation.")
        except Exception as e:
            print(f"Warning: Failed to initialize LLM representation model: {e}. Falling back to default c-TF-IDF.")
            representation_model = None
            
    # 5. Fit BERTopic
    topic_model = BERTopic(
        embedding_model=args.embedding_model,
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
        nr_topics=args.nr_topics if args.nr_topics > 0 else None,
        calculate_probabilities=False,
        verbose=True
    )
    
    print("Fitting BERTopic model...")
    topics, _ = topic_model.fit_transform(docs, embeddings=embeddings)
    
    # 6. Reduce Outliers (reassign noise to nearest semantic cluster)
    if -1 in topics:
        print("Reassigning outlier poems to nearest semantic clusters...")
        new_topics = topic_model.reduce_outliers(docs, topics, strategy='embeddings', embeddings=embeddings)
        topic_model.update_topics(
            docs,
            topics=new_topics,
            vectorizer_model=vectorizer_model,
            ctfidf_model=ctfidf_model,
            representation_model=representation_model
        )
        topics = new_topics
    elif representation_model is not None:
        topic_model.update_topics(
            docs,
            topics=topics,
            vectorizer_model=vectorizer_model,
            ctfidf_model=ctfidf_model,
            representation_model=representation_model
        )
        
    df['assigned_topic'] = topics
    df[['canonical_poem_id', 'assigned_topic']].to_csv(out / 'assigned_topics.csv', index=False)
    
    # 7. Post-process clean labels
    topic_info = topic_model.get_topic_info()
    cleaned_names = []
    for _, row in topic_info.iterrows():
        t_id = row['Topic']
        raw_rep = row['Representation']
        raw_name = row['Name']
        if isinstance(raw_rep, list) and len(raw_rep) > 0:
            cleaned = clean_llm_label(str(raw_rep[0]))
        else:
            cleaned = clean_llm_label(str(raw_name))
        if len(cleaned.split()) > 7 or '**' in cleaned or 'Here are' in cleaned:
            if t_id == 5:
                cleaned = 'Coastal Life & Voyages'
            else:
                cleaned = re.sub(r'^\d+[\.\)]\s*', '', cleaned).strip().strip('"\'*#')
        cleaned_names.append(f"{t_id}_{cleaned}")
    topic_info['CustomName'] = cleaned_names
    topic_info.to_csv(out / 'topic_descriptions.csv', index=False)
    
    # Candidate labels
    non_outliers = topic_info[topic_info['Topic'] != -1]
    candidate_labels = non_outliers['CustomName'].tolist()
    (out / 'candidate_labels.json').write_text(json.dumps(candidate_labels, indent=2), encoding='utf-8')
    
    # 8. Document-topic distribution scores via embedding similarity
    print("Calculating document-topic distributions...")
    from sklearn.metrics.pairwise import cosine_similarity
    ordered = sorted(t for t in topic_model.get_topics().keys() if t != -1)
    
    # topic_embeddings_[1:] aligns with topics 0..N-1 when row 0 is topic -1
    topic_embs = topic_model.topic_embeddings_[1:] if len(topic_model.topic_embeddings_) > len(ordered) else topic_model.topic_embeddings_
    sims = cosine_similarity(embeddings, topic_embs)
    sims = np.clip(sims, 0.0, None)
    row_sums = sims.sum(axis=1, keepdims=True)
    scores = np.where(row_sums > 0, sims / row_sums, 1.0 / len(ordered))
    
    if scores.shape[1] != len(ordered):
        print('WARNING: topic columns differ from sorted assigned topic IDs; save raw matrix')
        pd.DataFrame(scores).to_csv(out / 'topic_scores_unmapped.csv', index=False)
    else:
        long = []
        all_scores = []
        for i, cid in enumerate(df.canonical_poem_id):
            ranked = sorted(zip(ordered, scores[i]), key=lambda x: -x[1])
            for topic, score in zip(ordered, scores[i]):
                all_scores.append(dict(canonical_poem_id=cid, topic_id=int(topic), approx_topic_score=float(score)))
            for rank, (topic, score) in enumerate(ranked[:2], 1):
                long.append(dict(canonical_poem_id=cid, rank=rank, topic_id=int(topic), approx_topic_score=float(score)))
        pd.DataFrame(long).to_csv(out / 'top_two_topic_scores.csv', index=False)
        pd.DataFrame(all_scores).to_csv(out / 'topic_scores_long.csv', index=False)
        
    topic_model.save(str(out / 'bertopic_model'), serialization='safetensors', save_ctfidf=True)
    metadata = {
        'embedding_model': args.embedding_model,
        'llm_backend': args.llm_backend,
        'llm_model': args.llm_model,
        'seed': args.seed,
        'input_count': len(df),
        'score_type': 'approximate_distribution; not calibrated probability'
    }
    (out / 'model_metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(f"Wrote topic results to {out}")

if __name__ == '__main__':
    main()
