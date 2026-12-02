"""Native-image review pages, preserved WT regressions, and local notebook execution."""
from __future__ import annotations
import argparse
import csv
from datetime import datetime,timezone
import hashlib
import html
import json
import os
from pathlib import Path
import sys
import time

os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('MKL_NUM_THREADS','1')
os.environ.setdefault('PYTHONDONTWRITEBYTECODE','1')
import cv2
import numpy as np
from PIL import Image,ImageDraw
from evaluate_detector_repair import ROOT,OUT,read,write,sha,load,boundary_metrics


def cases():
    return read(OUT/'benchmark_manifest.json')['cases']+read(OUT/'orchard_manifest.json')['cases']


def gallery(run):
    folder=OUT/'runs'/run
    records=read(folder/'measurements.json')['rows']
    source={r['case_id']:r for r in cases()}
    identifiers=list(dict.fromkeys(r['case_id'] for r in records))
    methods=list(dict.fromkeys(r['method'] for r in records))
    lookup={(r['case_id'],r['method']):r for r in records}
    destination=folder/'review';destination.mkdir(exist_ok=True)
    pages=[]
    for start in range(0,len(identifiers),5):
        width=(len(methods)+1)*260
        page=Image.new('RGB',(width,5*275),'white');draw=ImageDraw.Draw(page)
        for index,name in enumerate(identifiers[start:start+5]):
            row=source[name];box=row['target_box'];top=index*275
            image=Image.open(ROOT/row['path']).convert('RGB').crop(box)
            image.thumbnail((255,210));page.paste(image,(0,top+42))
            draw.text((3,top+2),name.replace('LVIS-000000',''),fill='black')
            draw.text((3,top+17),row['species']+' '+row['split'],fill='black')
            for j,method in enumerate(methods,1):
                result=lookup[name,method]
                overlay=Image.open(folder/name/method/'overlay.png').convert('RGB').crop(box)
                overlay.thumbnail((255,210));page.paste(overlay,(j*260,top+42))
                draw.text((j*260+3,top+2),method+' '+result['status'],fill='black')
                draw.text((j*260+3,top+17),'IoU '+str(round(result['iou'],3)) if 'iou' in result else result.get('reason','')[:32],fill='black')
        filename=f'review_{start//5+1:02d}.png';page.save(destination/filename);pages.append(filename)
    parts=['<!doctype html><meta charset="utf-8"><title>Fruit boundary comparison</title>',
           '<style>body{font:16px system-ui;margin:24px}img{max-width:100%}td{padding:8px;vertical-align:top}details{margin:15px 0}</style>',
           '<h1>Fruit boundary comparison</h1><p>Green: independent visible reference. Magenta: predicted contour. Rejected candidates are shown when available. Native-resolution masks and metrics are stored beside each image; these pages only resize the display. Point and loose-box assistance were supplied to the alternatives.</p>']
    parts += [f'<a href="{p}"><img src="{p}" alt="comparison page"></a>' for p in pages]
    for name in identifiers:
        parts.append('<details><summary>'+html.escape(name)+'</summary><table>')
        for method in methods:
            r=lookup[name,method]
            path='../'+name+'/'+method+'/'
            parts.append('<tr><td>'+method+'</td><td>'+html.escape(r.get('reason',r['status']))+
                         '</td><td><a href="'+path+'overlay.png">Native overlay</a> | <a href="'+path+'measurement.json">Metrics</a></td></tr>')
        parts.append('</table></details>')
    (destination/'index.html').write_text('\n'.join(parts),encoding='utf8')
    columns=sorted(set().union(*(r.keys() for r in records)))
    with (folder/'measurements.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader();writer.writerows(records)
    print(destination/'index.html')


def duplicate_screen():
    records=[];rows=cases();fingerprints={}
    for row in rows:
        image=cv2.imdecode(np.fromfile(ROOT/row['path'],np.uint8),0)
        frequency=cv2.dct(cv2.resize(image,(32,32)).astype(np.float32))[:8,:8].flatten()
        fingerprints[row['case_id']]=frequency>np.median(frequency[1:])
    for i,a in enumerate(rows):
        for b in rows[i+1:]:
            distance=int(np.count_nonzero(fingerprints[a['case_id']]!=fingerprints[b['case_id']]))
            if distance<=10 or a['sha256']==b['sha256']:
                records.append(dict(first=a['case_id'],second=b['case_id'],hamming_distance=distance,
                                    same_bytes=a['sha256']==b['sha256'],cross_split=a['split']!=b['split']))
    write(OUT/'duplicate_screen.json',dict(method='SHA256 exact +64-bit DCT perceptual hash; candidate distance<=10',
        candidates=records,limitation='Different views from an unknown photographic session cannot be ruled out. COCO image ID and Commons source file define the split groups.'))
    print('Duplicate candidates:',records)


def wt():
    folder=OUT/'wt_regression'
    if folder.exists():raise FileExistsError('Preserve the previous WT run')
    folder.mkdir()
    rows=read(ROOT/'data/metadata/wt_fruit_crops.json')['crops']
    methods={k:load(k,before=k=='original') for k in ('original','traditional','ai')}
    results=[]
    for index,row in enumerate(rows,1):
        image=cv2.imdecode(np.fromfile(ROOT/row['crop_path'],np.uint8),1)
        # Published reviewed outlines are identity aids only, never independent truth.
        polygon=row.get('visible_body_outline_percent')
        point=None
        if polygon:
            guide=np.zeros(image.shape[:2],np.uint8)
            points=np.rint(np.asarray(polygon)*np.array([image.shape[1]-1,image.shape[0]-1])/100).astype(np.int32)
            cv2.fillPoly(guide,[points],1)
            y,x=np.unravel_index(cv2.distanceTransform(guide,cv2.DIST_L2,5).argmax(),guide.shape)
            point=(int(x),int(y))
        for kind,ns in methods.items():
            record=dict(crop_id=row['crop_id'],method=kind,sha256=sha(ROOT/row['crop_path']),
                prior_source_edge_flag=row.get('boundary_truncated'),identity_point=point,
                independent_ground_truth=False)
            directory=folder/row['crop_id']/kind;directory.mkdir(parents=True)
            try:
                arguments={} if kind=='original' else dict(target_point=point)
                result=ns['measure_hue'](image,return_masks=True,**arguments)
                record.update(status='accepted',hue_opencv=result['hue_opencv'],hue_degrees=result['hue'],
                    valid_pixels=result['valid_pixels'],roi=list(result['roi']),
                    boundary_sensitivity_max_H=result.get('boundary_sensitivity_max_H'))
                for key in ('fruit_mask','valid_mask'):
                    Image.fromarray((result[key]>0).astype(np.uint8)*255).save(directory/(key+'.png'))
            except (ValueError,RuntimeError,cv2.error) as error:
                record.update(status='rejected',reason=str(error))
            write(directory/'measurement.json',record);results.append(record)
        write(folder/'measurements.json',dict(rows=results))
        print('WT',index,len(rows),row['crop_id'],[(r['method'],r['status']) for r in results[-3:]],flush=True)
    write(folder/'execution.json',dict(python=sys.executable,candidates=len(rows),methods=list(methods),
        note='Regression inventory, not independent segmentation accuracy. Prior reviewed data were not updated.',
        completed_at_utc=datetime.now(timezone.utc).isoformat()))


def notebooks():
    import nbformat
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    execution=[]
    baseline=read(OUT/'baseline.json')
    for variable,subfolder in [('JUPYTER_CONFIG_DIR','config'),('JUPYTER_DATA_DIR','data'),
                              ('JUPYTER_RUNTIME_DIR','runtime'),('IPYTHONDIR','ipython'),
                              ('MPLCONFIGDIR','matplotlib'),('TEMP','temp'),('TMP','temp')]:
        local=ROOT/'tmp/detector_jupyter'/subfolder;local.mkdir(parents=True,exist_ok=True)
        os.environ[variable]=str(local)
    os.environ['MPLBACKEND']='module://matplotlib_inline.backend_inline'
    for name in ('Image_Detection_Traditional_Improved.ipynb','Image_Detection_AI_Improved.ipynb'):
        path=ROOT/'image_detection'/name
        notebook=nbformat.read(path,as_version=4)
        began=time.perf_counter()
        kernel=KernelManager(kernel_name='python3')
        kernel.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
        client=NotebookClient(notebook,km=kernel,timeout=180,resources={'metadata':{'path':str(path.parent)}})
        try:
            client.execute()
        finally:
            if client.kc is not None:client.kc.stop_channels()
            if kernel.has_kernel:kernel.shutdown_kernel(now=True)
        nbformat.write(notebook,path)
        execution.append(dict(path=path.relative_to(ROOT).as_posix(),seconds=time.perf_counter()-began,
                              cells=[c.execution_count for c in notebook.cells if c.cell_type=='code'],
                              python=sys.executable,sha256=sha(path),errors=[]))
        print('Executed and saved',name,flush=True)
    ledger=read(OUT/'authorized_notebook_edits.json')
    for row in ledger['files']:row['after_sha256']=sha(ROOT/row['path'])
    write(OUT/'authorized_notebook_edits.json',ledger)
    assert sha(ROOT/'image_detection/Image_Detection_Final.ipynb')==baseline['original_sha256']
    write(OUT/'notebook_execution.json',dict(runs=execution,completed_at_utc=datetime.now(timezone.utc).isoformat()))


def integrity():
    baseline=read(OUT/'baseline.json');changes=[]
    allowed={'image_detection/Image_Detection_Traditional_Improved.ipynb',
             'image_detection/Image_Detection_AI_Improved.ipynb','tests/test_wt_image_integration.py'}
    for row in baseline['files']+baseline['protected_research_files']:
        current=sha(ROOT/row['path'])
        if current!=row['sha256']:
            changes.append(dict(path=row['path'],before=row['sha256'],after=current,authorized=row['path'] in allowed))
    original=sha(ROOT/'image_detection/Image_Detection_Final.ipynb')
    report=dict(original_sha256=original,original_unchanged=original==baseline['original_sha256'],
                checked_files=len(baseline['files'])+len(baseline['protected_research_files']),changes=changes)
    write(OUT/'final_integrity.json',report)
    assert report['original_unchanged'] and all(r['authorized'] for r in changes),report
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['gallery','duplicates','wt','notebooks','integrity'])
    parser.add_argument('--run',default='cycle3')
    args=parser.parse_args()
    {'gallery':lambda:gallery(args.run),'duplicates':duplicate_screen,'wt':wt,'notebooks':notebooks,'integrity':integrity}[args.action]()
