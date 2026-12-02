"""Independent LVIS boundary review and source-grouped local detector comparison."""
from __future__ import annotations
import argparse
import ast
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time

os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/image_detection/repair_20261027'
DATA=ROOT/'data/images/detector_benchmark_20261027'
cv2.setNumThreads(1)

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))

def write(path,data):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf8')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def polygon_mask(annotation,shape):
    mask=np.zeros(shape[:2],np.uint8)
    for polygon in annotation['segmentation']:
        points=np.rint(np.asarray(polygon).reshape(-1,2)*256).astype(np.int32)
        cv2.fillPoly(mask,[points],1,shift=8)
    return mask>0

def prepare():
    if (OUT/'benchmark_manifest.json').exists():
        raise FileExistsError('Do not overwrite the frozen reference/split manifest.')
    inventory=read(OUT/'lvis_fruit_inventory.json')
    images={i['id']:i for i in inventory['images']}
    sources=read(OUT/'image_sources.json')['images']
    licenses={i['id']:i for i in inventory['annotation_license']}
    annotations=inventory['annotations']
    rows=[]
    for source in sources:
        metadata=images[source['image_id']]
        candidates=[a for a in annotations if a['image_id']==source['image_id']]
        # Predefine one target per original photo, prioritizing the rarer avocado category.
        avocados=[a for a in candidates if a['category_id']==27]
        target=max(avocados or candidates,key=lambda a:a['area'])
        species='avocado' if target['category_id']==27 else 'tomato'
        image=cv2.imdecode(np.fromfile(ROOT/source['path'],np.uint8),1)
        if tuple(image.shape[:2])!=(source['height'],source['width']):
            raise ValueError('Source dimensions differ from the independent annotation.')
        mask=polygon_mask(target,image.shape)
        distance=cv2.distanceTransform(mask.astype(np.uint8),cv2.DIST_L2,5)
        y,x=np.unravel_index(distance.argmax(),distance.shape)
        ys,xs=np.where(mask)
        width,height=int(xs.max()-xs.min()+1),int(ys.max()-ys.min()+1)
        px,py=max(12,round(width*.35)),max(12,round(height*.35))
        box=[max(0,int(xs.min())-px),max(0,int(ys.min())-py),
             min(image.shape[1],int(xs.max())+1+px),min(image.shape[0],int(ys.max())+1+py)]
        name=f"LVIS-{source['image_id']:012d}-{target['id']}"
        path=DATA/'reference_masks'/(name+'.png')
        path.parent.mkdir(parents=True,exist_ok=True)
        Image.fromarray(mask.astype(np.uint8)*255).save(path)
        row=dict(source,case_id=name,species=species,annotation_id=target['id'],
            reference_path=path.relative_to(ROOT).as_posix(),reference_sha256=sha(path),
            reference_origin='Independent LVIS v1 human polygon, fixed-point native rasterization',
            reference_precision_note='Rasterization can differ by about one boundary pixel from COCO API; boundary tolerance is2 native pixels.',
            target_point=[int(x),int(y)],target_box=box,source_group=f"COCO-{source['image_id']}",
            license=licenses[metadata['license']],flickr_url=metadata['flickr_url'],
            date_captured=metadata.get('date_captured'),pixel_area=int(mask.sum()),
            source_edge_contact=bool(mask[0].any() or mask[-1].any() or mask[:,0].any() or mask[:,-1].any()),
            review_status='pending',condition='pending original-only review')
        rows.append(row)
    # Freeze source-level partition before running any method on these photographs.
    for species in ('tomato','avocado'):
        ordered=sorted((r for r in rows if r['species']==species),key=lambda r:hashlib.sha256(r['source_group'].encode()).hexdigest())
        for i,row in enumerate(ordered):
            row['split']='heldout' if i%3==0 else 'development'
    write(OUT/'benchmark_manifest.json',dict(prepared_at_utc=datetime.now(timezone.utc).isoformat(),
        annotations_sha256=inventory['annotation_archive_sha256'],cases=rows,
        mask_policy='Visible LVIS instance boundaries only. No detector-derived reference masks. Cut/occluded cases remain in inventory.',
        assistance_policy='Point identifies instance. A35% loose box gives context, not a reference outline. Assisted results are reported separately from legacy unguided baseline.'))
    for start in range(0,len(rows),12):
        page=Image.new('RGB',(1600,1050),'white')
        draw=ImageDraw.Draw(page)
        for i,row in enumerate(rows[start:start+12]):
            image=np.array(Image.open(ROOT/row['path']).convert('RGB'))
            mask=np.array(Image.open(ROOT/row['reference_path']))>0
            contours,_=cv2.findContours(mask.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            overlay=image.copy()
            cv2.drawContours(overlay,contours,-1,(255,0,255),2)
            cv2.circle(overlay,tuple(row['target_point']),4,(0,255,255),-1)
            x,y=i%4*400,i//4*350
            draw.text((x+2,y+2),f"{start+i+1} {row['species']} {row['image_id']} {row['split']}",fill='black')
            for column,pixels in enumerate((image,overlay)):
                tile=Image.fromarray(pixels)
                tile.thumbnail((195,280))
                page.paste(tile,(x+column*200,y+25))
            draw.text((x+2,y+320),f"Reference edge contact={row['source_edge_contact']}",fill='black')
        page.save(OUT/f'reference_review_{start//12+1:02d}.png')
    print('Prepared independent references for',len(rows),'photos before inference.')

def load(kind,before=False):
    names={'original':'Image_Detection_Final.ipynb','traditional':'Image_Detection_Traditional_Improved.ipynb',
           'ai':'Image_Detection_AI_Improved.ipynb'}
    path=(OUT/'before/image_detection'/names[kind]) if before else (ROOT/'image_detection'/names[kind])
    notebook=read(path)
    cells=[''.join(c['source']) for c in notebook['cells'] if c['cell_type']=='code']
    ns={'cv2':cv2,'np':np}
    if kind=='original':
        tree=ast.parse('\n'.join(cells))
        tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
        exec(compile(tree,str(path),'exec'),ns)
    else:
        exec(compile(cells[0],str(path),'exec'),ns)
    return ns

def review_sources():
    manifest=read(OUT/'benchmark_manifest.json')
    if (OUT/'source_review_before_inference.json').exists():
        raise FileExistsError('Do not replace the initial independent source review')
    whole={5,12,13,14,17,40,41,42,43,46,47,48,49}
    uncertain={1,4,10,25,31}
    forms={3:'mashed',19:'mashed',38:'mixed cooked pieces',45:'mixed cooked pieces',
           10:'decorative non-fruit',4:'tiny object identity uncertain',25:'clipped sliced fruit/category uncertain',31:'category uncertain'}
    records=[]
    for number,row in enumerate(manifest['cases'],1):
        form=forms.get(number,'whole' if number in whole else 'cut or mixed food')
        condition='cluttered kitchen/utensils' if number in {1,4,11,17,25,27,28,31,33,42,43,46,47,49} else (
            'crowded produce display' if number in {5,12,13,14,40,41,48} else 'cluttered food/table setting')
        records.append(dict(case_id=row['case_id'],reference_sha256=row['reference_sha256'],
            reviewed_at_utc=datetime.now(timezone.utc).isoformat(),reviewer='Assistant visual review before detector inference',
            fruit_form=form,background=condition,
            reference_trustworthy=number not in uncertain,
            source_complete=not row['source_edge_contact'] and number not in uncertain,
            skin_color_eligible=number in whole and not row['source_edge_contact'] and number not in uncertain,
            reference_note='Independent dataset polygon checked visually. Does not reconstruct hidden skin. Rasterization has approximately one-pixel uncertainty.',
            condition_note='Source/label uncertain; retained as a flagged challenge, excluded from trusted boundary aggregation.' if number in uncertain else (
                'Cut flesh/food cannot be interpreted as whole-fruit ripening skin.' if number not in whole else 'Whole fruit in clutter; source boundary still requires review.')))
    write(OUT/'source_review_before_inference.json',dict(records=records))
    print('Source conditions frozen:',len(records),'photos; no detector predictions used.')

def smoke():
    path=ROOT/'data/images/wt_research/crops/MOU16-EXP-004/MOU16-EXP-004-000_Fig1A_CTRL_d00_fruit01.png'
    image=cv2.imdecode(np.fromfile(path,np.uint8),1)
    for kind in ('traditional','ai'):
        ns=load(kind)
        try:
            result=ns['measure_hue'](image,return_masks=True)
            print(kind,'complete MOU source',result['hue_opencv'])
        except ValueError as error:
            print(kind,'rejected',error)

def prepare_orchard():
    if (OUT/'orchard_manifest.json').exists():
        raise FileExistsError('Keep the pre-inference orchard annotations frozen.')
    sources=read(OUT/'orchard_sources.json')['images']
    polygons=[
        [(43,31.5),(46,32),(49,33.7),(52,37),(54.7,41),(56.3,45),(57.5,51),(59,55),(59.5,60),(57.3,68),(54,74),(50,80),(46,84),(43,86),(41,83),(40.4,77),(39,70),(37,65),(34,61),(36,52),(38.5,44)],
        [(645,658),(697,653),(755,666),(807,692),(841,732),(858,782),(857,835),(840,887),(821,907),(787,900),(756,884),(722,872),(671,861),(623,854),(576,865),(548,882),(528,855),(513,817),(512,778),(524,739),(551,703),(588,677),(616,671)],
        [(437,672),(465,668),(492,681),(524,701),(548,733),(563,773),(564,812),(555,847),(541,876),(518,899),(487,913),(454,917),(421,908),(393,890),(372,864),(360,832),(357,798),(364,762),(383,731),(401,700),(420,680)],
        [(29.1,24),(31.5,24.5),(33.2,27),(34.3,31.3),(35.6,36),(37.5,41),(39.7,47.1),(41.6,55),(42.5,62.6),(42.4,70),(40.3,77.4),(36.9,82.8),(32.2,85.8),(27.5,85.5),(23.7,83.4),(20.2,79.3),(18.2,74),(17.2,67),(17.2,59.5),(18.3,51.7),(20.8,43.3),(23.2,35.4),(25.4,28.7),(27.2,25.6)]]
    rows=[];reviews=[]
    for i,(source,polygon) in enumerate(zip(sources,polygons)):
        image=cv2.imdecode(np.fromfile(ROOT/source['path'],np.uint8),1)
        height,width=image.shape[:2]
        points=np.asarray(polygon,float)
        if i in (0,3):points*=np.array([width/100,height/100])
        points=np.rint(points).astype(np.int32)
        mask=np.zeros((height,width),np.uint8);cv2.fillPoly(mask,[points],1)
        name='COMMONS-'+Path(source['path']).stem
        path=DATA/'reference_masks'/(name+'.png');Image.fromarray(mask*255).save(path)
        distance=cv2.distanceTransform(mask,cv2.DIST_L2,5)
        y,x=np.unravel_index(distance.argmax(),distance.shape)
        bx,by,bw,bh=cv2.boundingRect(points)
        pad_x=round(.35*bw);pad_y=round(.35*bh)
        row=dict(source,case_id=name,image_id=name,source_group=source['source_page'],width=width,height=height,
            reference_path=path.relative_to(ROOT).as_posix(),reference_sha256=sha(path),
            reference_origin='Assistant visible-boundary polygon drawn before model inference; not an expert consensus mask',
            reference_polygon_native=points.tolist(),reference_boundary_uncertainty_px=8,
            target_point=[int(x),int(y)],target_box=[max(0,bx-pad_x),max(0,by-pad_y),min(width,bx+bw+pad_x),min(height,by+bh+pad_y)],
            source_edge_contact=False,split='development' if i in (0,2) else 'heldout',pixel_area=int(mask.sum()))
        rows.append(row)
        reviews.append(dict(case_id=name,reference_sha256=row['reference_sha256'],
            reviewed_at_utc=datetime.now(timezone.utc).isoformat(),reviewer='Assistant, original pixels before inference',
            fruit_form='occluded whole fruit' if i<2 else 'whole',background='dense foliage',
            reference_trustworthy=i>=2,source_complete=i>=2,skin_color_eligible=i>=2,
            condition_note='Leaf/stem occlusion creates uncertain visible edges; no hidden outline reconstructed.' if i<2 else
                'Visible whole avocado among leaves. Hand polygon has an8-pixel boundary uncertainty.'))
        rgb=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
        cv2.polylines(rgb,[points],True,(255,0,255),max(1,round(width/1000)))
        preview=Image.fromarray(rgb);preview.thumbnail((1200,900));preview.save(OUT/(name+'_reference.png'))
    write(OUT/'orchard_manifest.json',dict(cases=rows,records=reviews,created_before_inference=True))
    print('Frozen4 orchard references; two additional source-grouped held-out photos remain unused.')

def boundary_metrics(predicted,reference,tolerance=2):
    intersection=np.count_nonzero(predicted & reference)
    union=np.count_nonzero(predicted | reference)
    one=predicted & ~(cv2.erode(predicted.astype(np.uint8),np.ones((3,3),np.uint8))>0)
    two=reference & ~(cv2.erode(reference.astype(np.uint8),np.ones((3,3),np.uint8))>0)
    d_to_two=cv2.distanceTransform((~two).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    d_to_one=cv2.distanceTransform((~one).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    precision=float(np.mean(d_to_two[one]<=tolerance)) if one.any() else 0.
    recall=float(np.mean(d_to_one[two]<=tolerance)) if two.any() else 0.
    distances=np.concatenate([d_to_two[one],d_to_one[two]])
    return dict(iou=intersection/max(union,1),dice=2*intersection/max(predicted.sum()+reference.sum(),1),
        boundary_tolerance_px=tolerance,boundary_precision=precision,boundary_recall=recall,boundary_f=2*precision*recall/max(precision+recall,1e-12),
        boundary_distance_mean_px=float(distances.mean()) if distances.size else None,
        boundary_distance_p95_px=float(np.percentile(distances,95)) if distances.size else None)

def _diagnostics(folder,diagnostics):
    small={}
    for key,value in diagnostics.items():
        if isinstance(value,np.ndarray):
            filename=key+'.npz'
            np.savez_compressed(folder/filename,array=value)
            small[key]=filename
        elif isinstance(value,np.generic):small[key]=value.item()
        elif isinstance(value,tuple):small[key]=list(value)
        else:small[key]=value
    write(folder/'diagnostics.json',small)

def evaluate(run_name,split,methods_requested):
    folder=OUT/'runs'/run_name
    if folder.exists():
        raise FileExistsError('Keep each substantive comparison as a separate frozen run.')
    folder.mkdir(parents=True)
    # Preserve the exact executed definitions, separately from notebook outputs.
    import shutil
    snapshots=folder/'code_snapshots';snapshots.mkdir()
    for name in ('Image_Detection_Final.ipynb','Image_Detection_Traditional_Improved.ipynb','Image_Detection_AI_Improved.ipynb'):
        shutil.copy2(ROOT/'image_detection'/name,snapshots/name)
    manifest=read(OUT/'benchmark_manifest.json')
    reviews={r['case_id']:r for r in read(OUT/'source_review_before_inference.json')['records']}
    cases=manifest['cases'][:]
    if (OUT/'orchard_manifest.json').exists():
        orchard=read(OUT/'orchard_manifest.json')
        cases+=orchard['cases'];reviews.update({r['case_id']:r for r in orchard['records']})
    rows=[r for r in cases if split=='all' or r['split']==split]
    methods={}
    for label in methods_requested:
        kind=label.replace('_before','')
        methods[label]=load(kind,before=(kind=='original' or label.endswith('_before')))
    records=[]
    initial_hashes={k:sha(ROOT/'image_detection'/v) for k,v in (
        ('original','Image_Detection_Final.ipynb'),('traditional','Image_Detection_Traditional_Improved.ipynb'),('ai','Image_Detection_AI_Improved.ipynb'))}
    for number,row in enumerate(rows,1):
        if sha(ROOT/row['path'])!=row['sha256'] or sha(ROOT/row['reference_path'])!=row['reference_sha256']:
            raise ValueError('Source or independent reference changed after preparation.')
        image=cv2.imdecode(np.fromfile(ROOT/row['path'],np.uint8),1)
        reference=np.array(Image.open(ROOT/row['reference_path']))>0
        x1,y1,x2,y2=row['target_box']
        context=image[y1:y2,x1:x2].copy()
        local_point=(row['target_point'][0]-x1,row['target_point'][1]-y1)
        reference_review=reviews[row['case_id']]
        for label,ns in methods.items():
            directory=folder/row['case_id']/label
            directory.mkdir(parents=True)
            record=dict(case_id=row['case_id'],species=row['species'],split=row['split'],method=label,
                **{k:reference_review[k] for k in ('fruit_form','background','reference_trustworthy','source_complete','skin_color_eligible')},
                source_image_sha256=row['sha256'],reference_sha256=row['reference_sha256'],
                identical_context_pixel_sha256=hashlib.sha256(context.tobytes()).hexdigest(),target_box=row['target_box'],
                mode='shared loose context crop; target point supplied to alternatives; reference outline never supplied')
            started=time.perf_counter()
            predicted=None;valid=None;diagnostics={}
            try:
                if label in ('traditional','ai'):
                    result=ns['measure_hue'](image,return_masks=True,target_point=row['target_point'],target_box=row['target_box'])
                    predicted=result['fruit_mask'];valid=result['valid_mask']
                else:
                    arguments=dict(return_masks=True)
                    if label!='original':arguments['target_point']=local_point
                    result=ns['measure_hue'](context,**arguments)
                    predicted=np.zeros(reference.shape,bool);predicted[y1:y2,x1:x2]=result['fruit_mask']
                    valid=np.zeros(reference.shape,bool);valid[y1:y2,x1:x2]=result['valid_mask']
                diagnostics=result.get('segmentation_diagnostics',{})
                record.update(status='accepted',hue_opencv=result['hue_opencv'],hue_degrees=result['hue'],
                    valid_pixels=result['valid_pixels'],boundary_sensitivity_max_H=result.get('boundary_sensitivity_max_H'),
                    roi=list(result['roi']),measurement_signature=result.get('measurement_signature'))
                if label not in ('traditional','ai'):
                    record['roi']=[record['roi'][0]+x1,record['roi'][1]+y1,record['roi'][2]+x1,record['roi'][3]+y1]
                record['sample_background_fraction']=float(np.mean(~reference[valid]))
                # This is hue arithmetic, not a measured biological target for optimization.
                hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
                measured=ns['circular_hue_mean'](hsv[:,:,0][valid])
                if abs((measured-result['hue_opencv']+90)%180-90)>1e-9:
                    raise AssertionError('Hue did not use unchanged native source pixels.')
            except (ValueError,RuntimeError,cv2.error) as error:
                record.update(status='rejected',reason=str(error))
                diagnostics=getattr(error,'diagnostics',{})
                candidate=diagnostics.get('candidate_mask')
                if isinstance(candidate,np.ndarray) and candidate.shape==context.shape[:2]:
                    predicted=np.zeros(reference.shape,bool);predicted[y1:y2,x1:x2]=candidate>0
                elif isinstance(candidate,np.ndarray) and candidate.shape==reference.shape:
                    predicted=candidate>0
            record['seconds']=time.perf_counter()-started
            _diagnostics(directory,diagnostics)
            overlay=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
            contours,_=cv2.findContours(reference.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(overlay,contours,-1,(0,220,90),2)
            if predicted is not None:
                record.update(boundary_metrics(predicted,reference,8 if row['case_id'].startswith('COMMONS-') else 2))
                record['invalid_mask_accepted']=record['status']=='accepted' and record['iou']<.5
                record['clipped_source_accepted']=record['status']=='accepted' and row['source_edge_contact']
                Image.fromarray(predicted.astype(np.uint8)*255).save(directory/'body_mask.png')
                contours,_=cv2.findContours(predicted.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
                cv2.drawContours(overlay,contours,-1,(255,0,220),1)
            if valid is not None:
                Image.fromarray(valid.astype(np.uint8)*255).save(directory/'valid_mask.png')
            Image.fromarray(overlay).save(directory/'overlay.png')
            write(directory/'measurement.json',record)
            records.append(record)
        write(folder/'measurements.json',dict(rows=records))
        print(run_name,f'{number}/{len(rows)}',row['case_id'],[(r['method'],r['status']) for r in records[-len(methods):]],flush=True)
    write(folder/'execution.json',dict(completed_at_utc=datetime.now(timezone.utc).isoformat(),
        python=os.sys.executable,opencv=cv2.__version__,numpy=np.__version__,split=split,image_count=len(rows),
        methods=list(methods),notebook_hashes=initial_hashes,manifest_sha256=sha(OUT/'benchmark_manifest.json'),
        source_review_sha256=sha(OUT/'source_review_before_inference.json')))
    summaries=[]
    for label in methods:
        for species in ('tomato','avocado'):
            group=[r for r in records if r['method']==label and r['species']==species]
            trusted=[r for r in group if r['reference_trustworthy']]
            accepted=[r for r in trusted if r['status']=='accepted']
            summaries.append(dict(method=label,species=species,cases=len(group),trusted_cases=len(trusted),
                accepted=len(accepted),rejected=len(trusted)-len(accepted),
                mean_iou_accepted=float(np.mean([r['iou'] for r in accepted])) if accepted else None,
                mean_boundary_f_accepted=float(np.mean([r['boundary_f'] for r in accepted])) if accepted else None,
                invalid_accepted=sum(r.get('invalid_mask_accepted',False) for r in accepted),
                clipped_accepted=sum(r.get('clipped_source_accepted',False) for r in accepted)))
    write(folder/'summary.json',dict(groups=summaries))
    print(json.dumps(summaries,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','prepare-orchard','review-sources','smoke','evaluate'])
    parser.add_argument('--run',default='cycle1')
    parser.add_argument('--split',choices=['development','heldout','all'],default='development')
    parser.add_argument('--methods',nargs='+',default=['original','traditional_before','ai_before','traditional','ai'])
    args=parser.parse_args()
    if args.action=='evaluate':evaluate(args.run,args.split,args.methods)
    else:{'prepare':prepare,'prepare-orchard':prepare_orchard,'review-sources':review_sources,'smoke':smoke}[args.action]()
