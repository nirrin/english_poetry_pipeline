"""Supported research commands. Existing numbered scripts remain available."""
import argparse
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(prog='poetry-pipeline')
    sub=parser.add_subparsers(dest='command', required=True)
    audit=sub.add_parser('audit', help='Audit source reconstruction and completeness without fitting models')
    audit.add_argument('--input', required=True, type=Path)
    audit.add_argument('--bodies', type=Path, default=Path('data/prepared/bodies'))
    audit.add_argument('--out', required=True, type=Path)
    run=sub.add_parser('discover', help='Fit an isolated exploratory run; strict source gates apply')
    run.add_argument('--input', required=True, type=Path)
    run.add_argument('--out', required=True, type=Path)
    run.add_argument('--config', type=Path)
    run.add_argument('--use-llm', action='store_true')
    run.add_argument('--proposition-dossiers', type=Path)
    validate=sub.add_parser('validate', help='Controlled author-disjoint refits and held-out experiment')
    validate.add_argument('--input',required=True,type=Path)
    validate.add_argument('--out',required=True,type=Path)
    evidence=sub.add_parser('evaluate-evidence',help='Validate independently reviewed proposition evidence')
    evidence.add_argument('--input',required=True,type=Path)
    evidence.add_argument('--out',required=True,type=Path)
    evidence.add_argument('--bodies',type=Path,default=Path('data/prepared/bodies'))
    migrate=sub.add_parser('migrate-provenance',help='Reconstruct legacy text metadata; preserve independent-review requirements')
    migrate.add_argument('--input',required=True,type=Path)
    migrate.add_argument('--out',required=True,type=Path)
    migrate.add_argument('--bodies',type=Path,default=Path('data/prepared/bodies'))
    compare=sub.add_parser('compare',help='Descriptive taxonomy crosswalk between frozen runs')
    compare.add_argument('--left',required=True,type=Path)
    compare.add_argument('--right',required=True,type=Path)
    compare.add_argument('--out',required=True,type=Path)
    args=parser.parse_args()
    if args.command=='audit':
        from src.corpus.audit import audit_corpus
        print(json.dumps(audit_corpus(args.input,args.bodies,args.out),indent=2))
    elif args.command=='compare':
        from src.comparison import compare_runs
        result=compare_runs(args.left,args.right)
        with args.out.open('x') as f:json.dump(result,f,indent=2)
    elif args.command=='migrate-provenance':
        from src.corpus.migration import migrate_legacy
        result=migrate_legacy(args.input,args.bodies,args.out)
        print(json.dumps({k:result[k] for k in ('input_observations','reconstructed_candidates','excluded_nonpoems','status')},indent=2))
    elif args.command=='evaluate-evidence':
        from src.relational_evidence import evaluate_dossier
        result=evaluate_dossier(json.loads(args.input.read_text()),bodies_dir=args.bodies)
        with args.out.open('x') as f: json.dump(result,f,indent=2)
        print(result['status'])
    elif args.command=='validate':
        import pandas as pd
        from src.experiments import independent_experiment
        from src.config import PipelineConfig
        from src.run_registry import canonical,seal_artifacts
        args.out.mkdir(parents=True,exist_ok=False)
        result=independent_experiment(pd.read_csv(args.input,keep_default_na=False),PipelineConfig())
        (args.out/'experiment.json').write_text(json.dumps(canonical(result),indent=2))
        seal_artifacts(args.out)
    elif args.command=='discover':
        import pandas as pd
        from src.config import PipelineConfig
        from src.pipeline import TwoTierReflectivePipeline
        config=PipelineConfig(**json.loads(args.config.read_text())) if args.config else PipelineConfig()
        TwoTierReflectivePipeline(config).run(pd.read_csv(args.input,keep_default_na=False),use_llm=args.use_llm,output_dir=args.out,proposition_dossiers=json.loads(args.proposition_dossiers.read_text()) if args.proposition_dossiers else None)

if __name__=='__main__':
    main()
