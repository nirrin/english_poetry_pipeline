#!/usr/bin/env python3
"""Compatibility entry point for isolated, source-gated discovery runs."""
from pathlib import Path
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--sample-path',default='data/sample/sample_5000.csv')
    p.add_argument('--outdir',type=Path,required=True)
    p.add_argument('--limit',type=int,default=2000)
    p.add_argument('--use-llm',action='store_true')
    p.add_argument('--no-llm',dest='use_llm',action='store_false')
    p.add_argument('--target-macro-pillars',type=int,default=10)
    p.add_argument('--min-cluster-size',type=int,default=8)
    a=p.parse_args()
    import pandas as pd
    from src.config import PipelineConfig
    from src.pipeline import TwoTierReflectivePipeline
    df=pd.read_csv(a.sample_path,keep_default_na=False)
    if a.limit>0: df=df.head(a.limit).copy()
    config=PipelineConfig(target_nr_macro_pillars=a.target_macro_pillars,hdbscan_min_cluster_size=a.min_cluster_size)
    TwoTierReflectivePipeline(config).run(df,use_llm=a.use_llm,output_dir=a.outdir)

if __name__=='__main__': main()
