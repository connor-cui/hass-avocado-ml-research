"""Regression coverage for VS Code direct-file execution and project settings."""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
import tempfile
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]

class EditorEntrypointTests(unittest.TestCase):
    def test_direct_generator_files_from_project_parent_and_module_folder(self):
        env=os.environ.copy();env.pop('PYTHONPATH',None);env['PYTHONDONTWRITEBYTECODE']='1'
        for name in ['gwanpua2018_ode_parameter_sampling.py']:
            path=ROOT/'synthetic_data'/name
            for cwd in [ROOT,ROOT.parent,path.parent]:
                with self.subTest(file=name,cwd=cwd):
                    r=subprocess.run([sys.executable,str(path)],cwd=cwd,env=env,capture_output=True,text=True,timeout=60)
                    self.assertEqual(r.returncode,0,r.stderr)
                    self.assertIn('Imports passed',r.stdout)
                    self.assertIn('does not generate data',r.stdout)

    def test_large_environment_hashes_use_bounded_streaming(self):
        from test_project_layout import digest
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as directory:
            p=Path(directory)/'known_digest.bin';p.write_bytes(b'abc')
            with patch.object(Path,'read_bytes',side_effect=AssertionError('Do not load a complete environment binary into memory')):
                self.assertEqual(digest(p),'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')

    def test_package_imports_remain_silent(self):
        env=os.environ.copy();env.pop('PYTHONPATH',None);env['PYTHONDONTWRITEBYTECODE']='1'
        r=subprocess.run([sys.executable,'-c','from synthetic_data import gwanpua2018_ode_parameter_sampling'],cwd=ROOT,env=env,capture_output=True,text=True,timeout=60)
        self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(r.stdout,'')

    def test_scientific_function_asts_unchanged_by_editor_fix(self):
        before=json.loads((ROOT/'results/model/vscode_setup/before_sources.json').read_text(encoding='utf-8'))
        reviewed=json.loads((ROOT/'results/synthetic_data/final_refinement_20261021/input_guard_review.json').read_text(encoding='utf-8'))
        later=json.loads((ROOT/'results/model/project_audit_20261021/sampling_time_review.json').read_text(encoding='utf-8'))
        for name in ['synthetic_data/gwanpua2018_ode_parameter_sampling.py']:
            def functions(source):
                return {n.name:ast.dump(n,include_attributes=False) for n in ast.walk(ast.parse(source)) if isinstance(n,ast.FunctionDef)}
            original=functions(before[name]['source'])
            current=functions((ROOT/name).read_text(encoding='utf-8'))
            self.assertEqual(set(original),set(current))
            changed={key for key in current if current[key]!=original[key]}
            self.assertEqual(changed,set(reviewed['functions']))
            for key, evidence in reviewed['functions'].items():
                self.assertEqual(hashlib.sha256(original[key].encode()).hexdigest(),evidence['legacy_ast_sha256'])
                expected=evidence['reviewed_ast_sha256']
                if key in later['functions']:
                    # Follow the documented time-unit repair without rewriting
                    # the earlier editor/input-guard audit.
                    self.assertEqual(expected,later['functions'][key]['before_ast_sha256'])
                    expected=later['functions'][key]['after_ast_sha256']
                self.assertEqual(hashlib.sha256(current[key].encode()).hexdigest(),expected)

    def test_vscode_launches_explicit_project_interpreter(self):
        settings=json.loads((ROOT/'.vscode/settings.json').read_text())
        self.assertEqual(settings['python.defaultInterpreterPath'],'${workspaceFolder}/.venv/Scripts/python.exe')
        for config in json.loads((ROOT/'.vscode/launch.json').read_text())['configurations']:
            self.assertEqual(config['python'],settings['python.defaultInterpreterPath'])
            self.assertEqual(config['console'],'internalConsole')
            self.assertEqual(config['cwd'],'${workspaceFolder}')
            if config['name']=='Project: all regression tests':self.assertFalse(config['subProcess'])

if __name__=='__main__':unittest.main(verbosity=2)
