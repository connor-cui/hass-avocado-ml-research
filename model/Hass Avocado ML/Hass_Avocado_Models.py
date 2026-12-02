"""Discover and load clearly named copies of preserved Hass fold models."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent
EXPERIMENT = ROOT / 'direct_ml/multi_approach_augmentation'
PHASE = ROOT / 'research_phase_2_2026_11_11'

def catalog():
    return json.loads((PHASE / 'model_catalog.json').read_text(encoding='utf-8'))

def load_model(name):
    """Load a catalog model; retain the original module names used by joblib."""
    entries = [entry for entry in catalog() if entry['name'] == name]
    if len(entries) != 1:
        raise ValueError('Select one exact name from --list-models.')
    entry = entries[0]
    path = ROOT / entry['named_copy'] if entry['named_copy'] else Path(entry['original_path'])
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
        raise ValueError('Saved model hash does not match the catalog.')
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(EXPERIMENT / 'src'))
    import common  # Initializes the original dependency and pickle import paths.
    import joblib
    return joblib.load(path)
