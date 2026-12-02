"""Main Hass avocado ML entrypoint. Run without arguments for instructions."""
import argparse
import json
from pathlib import Path
import runpy
import sys
from Hass_Avocado_Models import ROOT, EXPERIMENT, catalog, load_model

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest='action')
    actions.add_parser('list-models', help='Show clearly named preserved fold models')
    predict = actions.add_parser('predict', help='Predict from a JSON list of feature dictionaries')
    predict.add_argument('--model', required=True)
    predict.add_argument('--rows', type=Path, required=True)
    predict.add_argument('--output', type=Path, required=True)
    train = actions.add_parser('train', help='Run the original grouped training workflow in a NEW run')
    train.add_argument('--phase', choices=['A', 'B', 'C', 'final'], required=True)
    train.add_argument('--run', required=True)
    args = parser.parse_args()
    if args.action == 'list-models':
        for entry in catalog():
            if entry['named_copy']:
                print(entry['name'])
        print('Full catalog: research_phase_2_2026_11_11/model_catalog.csv')
    elif args.action == 'predict':
        rows = json.loads(args.rows.read_text(encoding='utf-8'))
        model = load_model(args.model)
        predictions = model.predict(rows)[0]
        with args.output.open('x', encoding='utf-8') as stream:
            json.dump({'model': args.model, 'units': 'nmol/kg/s',
                       'predictions': predictions.tolist(),
                       'scope': 'Preserved development fold model; no external-validation claim'}, stream, indent=2)
    elif args.action == 'train':
        if not args.run or Path(args.run).name != args.run or args.run in ('.', '..'):
            parser.error('--run must be a single new folder name')
        if (EXPERIMENT / 'results' / args.run).exists() or (EXPERIMENT / 'models' / args.run).exists():
            parser.error('Use a new run name; preserved runs cannot be overwritten.')
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(EXPERIMENT / 'src'))
        sys.argv = [str(EXPERIMENT / 'src/workflow.py'), '--phase', args.phase, '--run', args.run]
        runpy.run_path(str(EXPERIMENT / 'src/workflow.py'), run_name='__main__')
    else:
        parser.print_help()
        print('\nRead START_HERE_Hass_Avocado_ML.md. No training starts without an explicit command.')

if __name__ == '__main__':
    current_commands = {'status', 'datasets', 'audit-data', 'models-current', 'evaluate-current',
                        'train-synthetic', 'reproduce-baselines', 'results-current', 'freeze-current',
                        'external-predict', 'external-score', 'verify-current'}
    if len(sys.argv) > 1 and sys.argv[1] in current_commands:
        current_source = Path(__file__).resolve().parent / 'research_phase_4_2026_11_14/src'
        sys.path.insert(0, str(current_source))
        from phase4_cli import main as current_main
        current_main(sys.argv[1:])
    else:
        main()
        if len(sys.argv) == 1:
            print('\nCurrent Phase 4: run status, datasets, audit-data, evaluate-current, '
                  'train-synthetic, models-current, results-current, freeze-current, '
                  'external-predict, external-score or verify-current. Historical commands above remain available.')
