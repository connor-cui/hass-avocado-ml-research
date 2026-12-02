"""Freeze and reproduce the two authorized notebook repairs, never the original."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/image_detection/repair_20261027'
FILES=['image_detection/Image_Detection_Final.ipynb',
       'image_detection/Image_Detection_Traditional_Improved.ipynb',
       'image_detection/Image_Detection_AI_Improved.ipynb',
       'data/models/u2netp/u2netp.onnx','data/models/u2netp/provenance.json',
       'scripts/process_wt_images.py','tests/test_wt_image_integration.py',
       'data/metadata/wt_fruit_crops.json','data/metadata/wt_image_review.json',
       'data/metadata/wt_observation_inventory.json',
       'results/image_detection/wt_research/execution.json',
       'results/image_detection/wt_research/per_image_measurements.json',
       'results/image_detection/wt_research/enriched_observations.json',
       'results/image_detection/wt_research/image_rejections.json']

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def freeze():
    if (OUT/'baseline.json').exists():
        raise FileExistsError('Preserve the first frozen baseline')
    records=[]
    for name in FILES:
        path=ROOT/name
        destination=OUT/'before'/name
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(path,destination)
        records.append(dict(path=name,sha256=sha(path)))
    originals=[]
    for folder in ('model','synthetic_data','data/experimental'):
        for path in (ROOT/folder).rglob('*'):
            if path.is_file() and path.suffix in ('.ipynb','.py','.xlsx','.pdf'):
                originals.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=sha(path)))
    baseline=dict(created_at_utc=datetime.now(timezone.utc).isoformat(),files=records,
                  protected_research_files=originals,
                  original_path=str(ROOT/FILES[0]),original_sha256=sha(ROOT/FILES[0]))
    (OUT/'baseline.json').write_text(json.dumps(baseline,indent=2),encoding='utf8')
    for name in FILES[:3]:
        notebook=json.loads((ROOT/name).read_text(encoding='utf8'))
        source='\n'.join(''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code')
        (OUT/(Path(name).stem+'_before.py')).write_text(source,encoding='utf8')
    print(json.dumps(dict(original_path=baseline['original_path'],sha256=baseline['original_sha256']),indent=2))

def apply():
    baseline=json.loads((OUT/'baseline.json').read_text())
    if sha(ROOT/FILES[0])!=baseline['original_sha256']:
        raise RuntimeError('Protected original differs from its frozen baseline')
    common=(OUT/'notebook_common.py').read_text(encoding='utf8')
    for kind,name in [('traditional',FILES[1]),('ai',FILES[2])]:
        # Build from the frozen notebook, preserving its four-cell organization.
        notebook=json.loads((OUT/'before'/name).read_text(encoding='utf8'))
        code=common+'\n\n'+(OUT/(kind+'_algorithm.py')).read_text(encoding='utf8')
        code+='\nIMPLEMENTATION_SHA256='+repr(hashlib.sha256(code.encode()).hexdigest())+'\n'
        compile(code,name,'exec')
        first=next(c for c in notebook['cells'] if c['cell_type']=='code')
        first.update(source=code.splitlines(keepends=True),outputs=[],execution_count=None)
        cells=[c for c in notebook['cells'] if c['cell_type']=='code']
        cells[-1].update(source=["measurement = None\n",
            "measurement = analyze_image(IMAGE_PATH, SQUARE_DIVISOR, DOWN_SHIFT, GLARE_PERCENTILE,\n",
            "                            target_point=TARGET_POINT, target_box=TARGET_BOX)\n"],outputs=[],execution_count=None)
        prose=[c for c in notebook['cells'] if c['cell_type']=='markdown']
        prose[0]['source']=[
            f"# {'Traditional foreground segmentation' if kind=='traditional' else 'Pretrained U2NETP foreground segmentation'}\n\n",
            ("The traditional version compares color and edge proposals, then refines one intended fruit with GrabCut. " if kind=='traditional' else
             "U2NETP predicts foreground saliency. It does not recognize tomato or avocado species, and a relative threshold is not a probability. With a target box, that map seeds RGB GrabCut refinement; the high-response interior is retained, and a large change in extent causes rejection. "),
            "Start with the photograph path below. For a cluttered scene, set TARGET_POINT inside the intended fruit and TARGET_BOX to a loose rectangle containing that whole fruit and a small background margin. The box identifies the instance; it is not returned as the fruit outline. Clipped, merged or ambiguous candidates are rejected rather than assigned a hue.\n"]
        prose[-1]['source']=[
            "The magenta contour is the body used to place the square. The final panel shows only original pixels used for color. Calyx or scar exclusions can be passed as excluded_skin_mask without moving that square. Hue is a circular mean: hue_opencv uses [0,180), while hue is twice that value in HSV degrees.\n\n",
            "Both one-pixel boundary perturbations repeat square placement and skin selection. Their hue change is a local robustness check, not a biological confidence interval. Stored diagnostics and measurement_signature bind the result to its image, target, settings and masks. A new result still needs boundary review before joining research data.\n"]
        (ROOT/name).write_text(json.dumps(notebook,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    assert sha(ROOT/FILES[0])==baseline['original_sha256']
    write_records=[]
    for name in FILES[1:3]:
        prior=next(r for r in baseline['files'] if r['path']==name)
        write_records.append(dict(path=name,before_sha256=prior['sha256'],after_sha256=sha(ROOT/name)))
    (OUT/'authorized_notebook_edits.json').write_text(json.dumps(dict(
        authorization='User task6209bb04: change only the two improved detectors; original read-only',
        original_sha256=baseline['original_sha256'],files=write_records),indent=2),encoding='utf8')
    print('Updated only the two authorized notebook implementations.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['freeze','apply'])
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    freeze() if args.action=='freeze' else apply()
