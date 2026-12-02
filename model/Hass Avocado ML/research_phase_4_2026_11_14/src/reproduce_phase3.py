"""Execute the unchanged Phase 3 science with audited integrity and new output paths."""

import ast
import copy
import inspect
import json
from phase4_common import HERE,PHASE3,check_sources,sha256,write_json
import run_phase3 as original


def run(name):
    check_sources()
    output=HERE/"phase3_reproduction"
    (output/"results").mkdir(parents=True,exist_ok=True)
    (output/"models").mkdir(exist_ok=True)
    tree=ast.parse(inspect.getsource(original.run)); before=copy.deepcopy(tree)
    class RedirectOutput(ast.NodeTransformer):
        changed=0
        def visit_Assign(self,node):
            if any(isinstance(t,ast.Name) and t.id in ("destination","models") for t in node.targets):
                for child in ast.walk(node.value):
                    if isinstance(child,ast.Name) and child.id=="HERE":child.id="OUTPUT_ROOT";self.changed+=1
            return node
        def visit_If(self,node):
            if isinstance(node.test,ast.Compare) and isinstance(node.test.left,ast.Attribute) and node.test.left.attr=="parent":
                for child in ast.walk(node.test):
                    if isinstance(child,ast.Name) and child.id=="HERE":child.id="OUTPUT_ROOT";self.changed+=1
            self.generic_visit(node);return node
    redirect=RedirectOutput();tree=redirect.visit(tree)
    assert redirect.changed==3
    restored=copy.deepcopy(tree)
    for node in ast.walk(restored):
        if isinstance(node,ast.Name) and node.id=="OUTPUT_ROOT":node.id="HERE"
    assert ast.dump(restored)==ast.dump(before),"A non-output statement changed"
    namespace=dict(original.__dict__,OUTPUT_ROOT=output,check_preservation=lambda:check_sources()["historical_files_checked"])
    exec(compile(ast.fix_missing_locations(tree),str(__file__),"exec"),namespace)
    namespace["run"](name,final=True)
    reproduced=output/"results"/name
    matches={}
    for file in ("predictions.csv","macro.csv","per_barrel.csv","synthetic_training_rows.csv","calibration_cache.json","generation_manifests.json","initialization.json"):
        matches[file]=sha256(reproduced/file)==sha256(PHASE3/"results/final"/file)
    assert all(matches.values()),matches
    write_json(reproduced/"phase3_reproduction_verification.json",dict(passed=True,exact_scientific_file_matches=matches,
        source_function_ast_unchanged_except_three_output_paths=True,source_integrity=check_sources()))
    print(json.dumps(matches))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--run",default="verified")
    run(parser.parse_args().run)
