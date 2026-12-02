"""Assemble evidence without rerunning or tuning the held-out detectors."""
from collections import Counter
import csv
from datetime import datetime,timezone
import html
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from evaluate_detector_repair import ROOT,OUT,read,write,sha,polygon_mask,boundary_metrics,load
from audit_detector_repair import cases


def mean(rows,key):
    values=[r[key] for r in rows if r.get(key) is not None]
    return float(np.mean(values)) if values else None


def summarize(rows):
    accepted=[r for r in rows if r['status']=='accepted']
    proposed=[r for r in rows if 'iou' in r]
    return dict(cases=len(rows),accepted=len(accepted),rejected=len(rows)-len(accepted),
        acceptance_rate=len(accepted)/len(rows) if rows else None,
        mean_iou_accepted=mean(accepted,'iou'),mean_dice_accepted=mean(accepted,'dice'),
        mean_boundary_f_accepted=mean(accepted,'boundary_f'),
        mean_boundary_distance_px_accepted=mean(accepted,'boundary_distance_mean_px'),
        mean_boundary_p95_px_accepted=mean(accepted,'boundary_distance_p95_px'),
        available_contours=len(proposed),mean_iou_available_contours=mean(proposed,'iou'),
        iou_with_no_contour_as_zero=sum(r.get('iou',0) for r in rows)/len(rows) if rows else None,
        invalid_accepted=sum(r.get('invalid_mask_accepted',False) for r in accepted),
        wrong_instance_accepted=sum(r.get('wrong_instance_screen',False) for r in accepted),
        clipped_accepted=sum(r.get('clipped_source_accepted',False) for r in accepted),
        mean_sample_background_fraction=mean(accepted,'sample_background_fraction'),
        mean_square_coverage=mean(accepted,'square_coverage'),
        max_boundary_sensitivity_raw_H=max((r['boundary_sensitivity_max_H'] for r in accepted if r.get('boundary_sensitivity_max_H') is not None),default=None))


def baseline_hue(image,body,interior_pixels):
    """Evaluation-only reconstruction, checked against each saved baseline hue."""
    contour=max(cv2.findContours(body.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
    x,y,w,h=cv2.boundingRect(contour);moments=cv2.moments(contour)
    cx=int(moments['m10']/moments['m00']);cy=int(moments['m01']/moments['m00'])+int(.1*h)
    half=max(1,int(np.sqrt(cv2.contourArea(contour)/3.5))//2)
    square=np.zeros(body.shape,bool)
    square[max(cy-half,y):min(cy+half,y+h),max(cx-half,x):min(cx+half,x+w)]=True
    hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
    interior=cv2.erode(body.astype(np.uint8),np.ones((3,3),np.uint8))>0 if interior_pixels else body
    usable=interior & (hsv[:,:,1]>40) & (hsv[:,:,2]>40)
    if not usable.any():raise ValueError('No usable skin')
    valid=usable & square & (hsv[:,:,2]<=np.percentile(hsv[:,:,2][usable],96))
    if valid.sum()<30:raise ValueError('Too few skin pixels')
    values=hsv[:,:,0][valid];result=np.exp(1j*values*(2*np.pi/180)).mean()
    if abs(result)<1e-8:raise ValueError('Circular mean undefined')
    return float(np.angle(result)%(2*np.pi)*180/(2*np.pi))%180


def main():
    source={r['case_id']:r for r in cases()}
    records=[]
    for run in ('cycle3','cycle4','cycle5','heldout_final'):
        for r in read(OUT/'runs'/run/'measurements.json')['rows']:
            if (run=='cycle3' and r['method'] in ('original','traditional_before','ai_before')
                or run=='cycle4' and r['method']=='traditional'
                or run=='cycle5' and r['method']=='ai' or run=='heldout_final'):
                records.append(dict(r,artifact_run=run))
    assert len(records)==53*5
    inventory=read(OUT/'lvis_fruit_inventory.json')
    annotations=inventory['annotations']
    features={};other_masks={};parts=[]
    comparison=OUT/'final_review';comparison.mkdir(exist_ok=True)
    for name,row in source.items():
        image=cv2.imdecode(np.fromfile(ROOT/row['path'],np.uint8),1)
        reference=np.array(Image.open(ROOT/row['reference_path']))>0
        hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
        good=reference & (hsv[:,:,1]>40) & (hsv[:,:,2]>40)
        raw=load('traditional')['circular_hue_mean'](hsv[:,:,0][good]) if good.any() else None
        if raw is None:color='dark/low saturation'
        elif raw<20 or raw>165:color='red/orange'
        elif raw<38:color='yellow/olive'
        elif raw<90:color='green'
        else:color='other/mixed'
        point=row['target_point'];height,width=image.shape[:2]
        if 'image_id' in row:
            others=[a for a in annotations if a['image_id']==row['image_id'] and a['id']!=row['annotation_id']]
            masks=[(a['id'],polygon_mask(a,image.shape)) for a in others]
        else:masks=[]
        features[name]=dict(color_descriptor=color,reference_hsv_mean_raw_H=raw,
            descriptor_note='Photographic HSV grouping, not a biological ripening-stage label or color calibration.',
            target_area_px=int(reference.sum()),resolution_group='small' if reference.sum()<2500 else 'larger',
            position_group='off-center' if abs(point[0]/width-.5)>.2 or abs(point[1]/height-.5)>.2 else 'central',
            reference_glare_fraction=float(np.mean(hsv[:,:,2][reference]==255)),
            glare_group='clipped highlights' if np.mean(hsv[:,:,2][reference]==255)>.01 else 'no extensive clipping',
            annotated_neighbor_fruits=len(masks),source_edge_contact=row['source_edge_contact'])
        group=[r for r in records if r['case_id']==name]
        combined=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
        colors={'original':(255,140,0),'traditional':(0,120,255),'ai':(255,0,220)}
        contours,_=cv2.findContours(reference.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(combined,contours,-1,(0,220,90),2)
        for r in group:
            folder=OUT/'runs'/r['artifact_run']/name/r['method']
            mask_path=folder/'body_mask.png'
            r.update(features[name])
            if mask_path.exists():
                predicted=np.array(Image.open(mask_path))>0
                best=max(((float(np.count_nonzero(predicted&m)/max(np.count_nonzero(predicted|m),1)),identifier)
                          for identifier,m in masks),default=(0,None))
                r.update(best_other_instance_iou=best[0],best_other_annotation_id=best[1],
                    wrong_instance_screen=best[0]>.5 and best[0]>r.get('iou',0))
                if r['method'] in colors:
                    contours,_=cv2.findContours(predicted.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
                    cv2.drawContours(combined,contours,-1,colors[r['method']],1)
            if r['status']=='accepted':
                x1,y1,x2,y2=r['roi'];r['square_coverage']=r['valid_pixels']/max((x2-x1)*(y2-y1),1)
                if r['method'] in ('original','traditional_before','ai_before'):
                    bx1,by1,bx2,by2=row['target_box']
                    context=image[by1:by2,bx1:bx2]
                    body=predicted[by1:by2,bx1:bx2]
                    base=baseline_hue(context,body,r['method']!='original')
                    difference=abs((base-r['hue_opencv']+90)%180-90)
                    if difference>1e-8:raise AssertionError(('Baseline color reconstruction differs',name,r['method'],difference))
                    changes=[]
                    try:
                        for operation in (cv2.MORPH_ERODE,cv2.MORPH_DILATE):
                            variant=cv2.morphologyEx(body.astype(np.uint8),operation,np.ones((3,3),np.uint8))>0
                            raw=baseline_hue(context,variant,r['method']!='original')
                            changes.append(abs((raw-base+90)%180-90))
                        r['boundary_sensitivity_max_H']=max(changes)
                        r['boundary_remeasurement']='Evaluation-only full square/pixel reconstruction; exact base hue verified; protected implementation untouched'
                    except ValueError:
                        r['boundary_sensitivity_max_H']=None
                        r['boundary_remeasurement']='At least one perturbed measurement failed; no zero substituted'
        Image.fromarray(combined).save(comparison/(name+'_combined.png'))
        tile=Image.fromarray(combined).crop(row['target_box']);tile.thumbnail((600,450))
        tile.save(comparison/(name+'_preview.jpg'),quality=90)
        parts.append('<h2>'+html.escape(name)+'</h2><p>'+row['species']+' / '+row['split']+
                     ' / '+features[name]['color_descriptor']+'</p><a href="'+name+'_combined.png"><img src="'+name+'_preview.jpg"></a><table>')
        for r in group:
            link='../runs/'+r['artifact_run']+'/'+name+'/'+r['method']+'/'
            text=r.get('reason',f"Hue {r.get('hue_degrees',0):.2f} HSV degrees")
            parts.append('<tr><td>'+r['method']+'</td><td>'+r['status']+'</td><td>'+html.escape(text)+
                '</td><td>'+('IoU %.3f'%r['iou'] if 'iou' in r else 'No contour')+
                '</td><td><a href="'+link+'overlay.png">Native boundary</a> | <a href="'+link+'measurement.json">Run details</a></td></tr>')
        parts.append('</table>')
    (comparison/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Final detector audit</title><style>body{font:16px system-ui;max-width:1250px;margin:24px auto}td{padding:8px;vertical-align:top}img{max-width:100%}</style><h1>Final detector audit:53 source photographs</h1><p>Green: reference; orange: original; blue: traditional; magenta: AI. Rejected proposals may be drawn. Each native link shows one method clearly; previews resize only the display. Rows preserve every difficult case. Mixed food is a segmentation stress test, not ripening-skin data.</p>'+''.join(parts),encoding='utf8')
    write(OUT/'source_characteristics.json',dict(records=features))
    write(OUT/'final_measurements.json',dict(rows=records))
    columns=sorted(set().union(*(r.keys() for r in records)))
    with (OUT/'final_measurements.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader();writer.writerows(records)
    summaries=[]
    for split in ('development','heldout'):
        for method in ('original','traditional_before','ai_before','traditional','ai'):
            for species in ('tomato','avocado'):
                group=[r for r in records if r['split']==split and r['method']==method and r['species']==species and r['reference_trustworthy']]
                summaries.append(dict(split=split,method=method,species=species,**summarize(group)))
    write(OUT/'final_summary.json',dict(groups=summaries,
        warnings=['Accepted-only metrics are conditional on different selected subsets. Also inspect rejection rates and all available contours.',
                  'Wrong-instance screen detects only greater IoU with another annotated fruit; it cannot detect every identity error.',
                  'CV rasterization can differ about1 boundary pixel; LVIS tolerance2px, hand orchard polygons8px.',
                  'No inference about general fruit-skin accuracy from cut-food segmentation is justified.']))
    strata=[]
    for key in ('color_descriptor','background','resolution_group','position_group','glare_group','fruit_form','source_edge_contact'):
        for value in sorted({str(r[key]) for r in records}):
            for split in ('development','heldout'):
                for method in ('original','traditional','ai'):
                    group=[r for r in records if str(r[key])==value and r['split']==split and r['method']==method and r['reference_trustworthy']]
                    if group:strata.append(dict(characteristic=key,value=value,split=split,method=method,**summarize(group)))
    write(OUT/'performance_by_condition.json',dict(groups=strata))
    wt=read(OUT/'wt_regression/measurements.json')['rows']
    write(OUT/'wt_regression/summary.json',dict(candidates=len(wt)//3,status_counts={k:dict(Counter(r['status'] for r in wt if r['method']==k)) for k in ('original','traditional','ai')},
        note='Includes all139 previous candidates; these are unapproved detector proposals, not revised WT research measurements.'))
    document(records,summaries,wt)
    print(json.dumps([r for r in summaries if r['split']=='heldout'],indent=2))


def document(records,summaries,wt):
    lines=['# Detector repair and independent boundary audit —27 October2026',
        '', 'The two alternatives execute locally, preserve the original measurement interface, and now reject several known classes of unsafe measurements. **The broader goal of reliable automatic segmentation across arbitrary cluttered photographs is not established.** The traditional method abstains heavily; the AI still accepts an inaccurate cooked-tomato contour on development data. Neither should automatically approve new research measurements.',
        '', '## Original and research integrity',
        '', '`image_detection/Image_Detection_Final.ipynb` remained at its original location and SHA256 `54ad1b66c65657b065bb68bebea3310bac341ef4606c7da1cc278d589ca842e9`. Code, Markdown, outputs and metadata are unchanged. `baseline.json` preserves the initial ledger and copies. `final_integrity.json` compares31 protected/source records. The mechanistic models, synthetic generators, experimental compilation, verified weights and existing WT processing results were not changed.',
        '', 'Only the two alternative notebooks received algorithm changes. `tests/test_wt_image_integration.py` now recognizes an explicit two-path authorization ledger for those changes; all other existing frozen-file guards remain. The original19 integration tests pass, together with13 focused detector tests. Logs: `wt_integration_tests.log` and `focused_tests.log`.',
        '', '## What changed',
        '', '| Repair-note issue | Applied correction | Evidence and remaining limit |',
        '|---|---|---|',
        '| T1: crop completeness | Record color-proposal contact before GrabCut; distinguish an interior context window from the original image edge. A known clipped/occluded source explicitly rejects. | Cycle1 overrejected all32 development cases; cycle2 corrected the source/window distinction. No mask is approved just because forced background removed its edge. Absence of detected contact is not proof of source completeness. |',
        '| T2: intended fruit | Target point and optional loose box; every selected proposal must contain that point; ambiguity raises an error. No geometric-score fallback to a different fruit. | Analytic tests include a smaller elongated off-center target beside a larger object, separate and touching fruit. Connected-lobe checks are conservative heuristics, not perfect instance recognition. |',
        '| T3–T4: partial patches and seeds | Traditional color/edge proposals plus RGB GrabCut; boxed results require a matching body proposal. Preserve initial/final GrabCut labels. | Cycle3 found bright avocado patches and utensils entering mixed-food masks. Cycle4 rejected unsupported extents, but also rejects some good contours. Edge support alone never establishes correctness. |',
        '| T5/A4: body versus sampled skin | A separate excluded_skin_mask never changes geometric area/centroid/square. Recompute square, usable pixels and circular hue after both one-pixel erosion and dilation. |13 regressions exercise exclusions, glare, original-pixel HSV, minimum coverage, perturbations and periodic hue. The2 raw-H stability limit is an engineering review threshold, not measured tomato error. |',
        '| A1–A2: saliency and target identity | Cached U2NETP produces foreground saliency; point association, original maps/ranges, threshold-neighborhood masks and disagreements remain visible. | Relative0.5 is not a probability. Connected fruit or unrelated foreground can still cause abstention or errors. |',
        '| A3: preprocessing/output | Match rembg2.0.57 RGB conversion, Lanczos320 input, per-image maximum, channel means/stds, NCHW float32, first output, quantize-then-Lanczos restoration. | Exact input-array parity test passes. No unsupported output-head or larger-model replacement. An optional bilinear restore exists for investigation but was not selected or claimed superior. |',
        '| A3–A4: contour recovery | In a guided context, saliency seeds RGB refinement. High-response interior plus the identity point are retained; a large prior/refined extent change rejects. Nearby thresholds must agree. | Cycle3 recovered more cases but accepted extra bad masks. Cycles4–5 limited unsupported changes and prevented some dark-shoulder loss. Whole-body accuracy remains dependent on usable saliency. |',
        '| A5: portability/cache | Project-relative or explicit weight path, SHA verification on every load, cache keyed by resolved path/hash/mtime. No runtime download or hosted inference. | Genuine local CPU inference; changed-path and missing/corrupt-weight regressions pass. Weight SHA `309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8`. |',
        '| A6: independent evaluation | Frozen LVIS human references and source-grouped split before inference; additional pre-inference manual orchard outlines. | No detector output supplied its own truth; uncertain boundaries excluded from trusted aggregates. No segmentation fine-tuning or synthetic-photo accuracy claims. |',
        '', 'The notebooks remain four cells each, with their implementation embedded in the file. They do not import project helper modules. The AI needs its existing verified weight file and ordinary installed packages. The displayed default example is a complete published cherry-tomato crop; the original tightly cropped photographs may correctly trigger an edge-contact rejection. Set IMAGE_PATH, TARGET_POINT and TARGET_BOX for another photo.',
        '', '## Photographs, references and fair comparison',
        '', 'There are53 authentic photographs:49 LVIS/COCO source photos and4 Commons orchard photos. All original bytes, URLs, SHA256s, dimensions, source identifiers, per-image licenses and Flickr links are retained in `benchmark_manifest.json`, `image_sources.json`, `orchard_sources.json` and `orchard_manifest.json`. COCO photographs have different licenses: do not treat them all as CC BY. The downloadable source images were not recolored, synthesized or replaced.',
        '', 'LVIS boundaries were independently drawn by dataset annotators. All source/reference contact sheets were inspected before inference. Five LVIS targets with ambiguous identity/boundaries remain inventoried but are excluded from trusted numeric summaries. The four orchard polygons were drawn from original pixels before inference; these are assistant annotations, not expert consensus. Two leaf-occluded green-tomato outlines are qualitative only. The two whole-avocado references carry approximately8-pixel annotation uncertainty.',
        '', 'Reference polygons are rasterized at native resolution using fixed-point OpenCV filling. This can differ by about one boundary pixel from the COCO API. LVIS boundary precision/recall/F use2 native pixels; orchard hand references use8 pixels. Do not pool those tolerances as one uniform precision claim. IoU, Dice and boundary distances are stored alongside the full-resolution masks.',
        '', 'All five methods saw identical source RGB context pixels. The three implementation families are original, traditional and AI; the old traditional/AI versions are also frozen comparators. The alternatives receive a target point and a loose35%-margin box derived before inference. This is an **assisted instance benchmark**, not an automatic fruit-discovery benchmark. The original has no target-point interface. Its results therefore reflect its unchanged legacy selection behavior within the same crop. No reference outline is given to a detector.',
        '', 'There are34 development and19 held-out photographs. The LVIS split was fixed before inference; orchard images were separately assigned before their inference. `duplicate_screen.json` found no exact or DCT-hash candidates at Hamming distance≤10. COCO image IDs and Commons source files define source groups. Unknown photographer/session/fruit relationships cannot be ruled out, so this is not demonstrated session-independent or publication-independent validation.',
        '', 'The sample is biased toward cluttered prepared-food photos. It includes cut, cooked and mashed fruit to expose segmentation failures; these cannot supply fruit-skin ripening labels. Green/yellow tomatoes among foliage are represented by only two occluded orchard photos. Coverage of orange tomatoes, red-on-red backgrounds, complete green fruit and controlled lighting is insufficient for broad subgroup claims. `source_characteristics.json` and `performance_by_condition.json` expose native target size, position, photographic HSV grouping, glare, backgrounds, neighboring annotations and source-edge conditions. HSV color groupings are descriptive, not biological ripeness assignments.',
        '', '## Held-out results',
        '', 'The following table uses usable LVIS references only, excluding the manual orchard masks and ambiguous LVIS target. “Accepted” means that the code returned a usable hue after its safeguards; it does not mean that a person approved the contour. Mean IoU is conditional on each method’s accepted subset, so it is not a fair standalone ranking. A zero in the accepted column does not imply that every proposed contour was wrong: some accurate boundaries failed hue/coverage checks.',
        '', '| Method | Fruit | Accepted / reference cases | Mean IoU of accepted | Accepted IoU<0.5 |',
        '|---|---|---:|---:|---:|']
    for method in ('original','traditional_before','ai_before','traditional','ai'):
        for species in ('tomato','avocado'):
            group=[r for r in records if r['split']=='heldout' and r['method']==method and r['species']==species and r['reference_trustworthy'] and r['case_id'].startswith('LVIS-')]
            summary=summarize(group);value=summary['mean_iou_accepted']
            lines.append(f"| {method} | {species} | {summary['accepted']}/{summary['cases']} | {'—' if value is None else f'{value:.3f}'} | {summary['invalid_accepted']} |")
    lines += ['', 'Including the additional trusted orchard avocado, the AI returns4 measurements among17 usable held-out references (one tomato and three avocados). The traditional method returns1/17. Neither accepted a held-out mask with IoU<0.5. These small accepted counts do **not** establish a zero population error rate. The original accepted all17, all below0.5. Old alternatives sometimes recover good contours that the conservative new methods reject. The new versions are not uniformly superior on every image or every coverage measure.',
        '', '`final_measurements.json`/`.csv` include every case and method, accepted and rejected. `final_summary.json` reports all available contour IoUs as well as accepted-only metrics, Dice, boundary F/distances, rejection counts, square coverage and sample contamination. The IoU<0.5 flag is a screening convention, not a universal scientific acceptance threshold. Wrong-instance screening compares overlap with other annotated fruit instances; a zero count cannot exclude unannotated distractors or broad merged masks.',
        '', 'All actual color measurements were checked against unchanged native RGB pixels. For the original and frozen alternatives, the reporting harness reconstructs their existing square/filter rules and first verifies exact agreement with their saved base hue, then measures full erosion/dilation variants. This evaluation does not patch or save the protected original. For new methods, the notebook itself performs those full perturbations. Missing/failed perturbation results are null, never invented zero hues.',
        '', '## Five critique/correction/test rounds',
        '', '1. **Cycle1:** initial repairs compared all five methods on32 development photographs. The traditional method rejected everything because a loose context edge was mistaken for an original-source edge. AI maps reduced some unsafe acceptance but still included unrelated foreground.',
        '2. **Cycle2:** corrected the traditional source/window distinction and probable-foreground initialization, then retested32 development photographs. Traditional acceptance recovered, but mixed-food masks and a cooked-tomato AI mask remained inaccurate.',
        '3. **Cycle3:** tested neural-prior RGB GrabCut across nearby thresholds on34 development photos, including two orchard photos with frozen references. More cases returned, but new wrong extents appeared and both RGB methods could retain only a bright avocado patch. This trial was not declared successful.',
        '4. **Cycle4:** required traditional proposal/refinement agreement and AI prior/refinement extent agreement; restored conservative saliency edge rejection. Retested both on34 development photos. Unsupported masks fell, at a substantial cost in coverage. Diagnostics now preserve failed boundary remeasurements.',
        '5. **Cycle5:** high-response saliency interior seeds prevent a single bright point from discarding darker shoulders. Retested AI on34 development photos. This recovered the whole foliage avocado more reasonably while retaining extent checks. The cooked-tomato case `LVIS-000000533045-183278` still returns an inaccurate contour (IoU0.427), despite stable central hue. This is direct evidence that stable hue does not validate segmentation.',
        '', 'Final algorithm choices were frozen in `final_choice_before_heldout.json` before the19-photo held-out run. No algorithm tuning followed that run; later edits affected explanatory Markdown, test/report tools and kernel cleanup only. Native overlays from the held-out run were visually inspected afterward. Exact notebook snapshots accompany cycles4,5 and held-out runs. Cycles1–3 retain measurements and execution hashes but do not all have complete per-round code snapshots; those early trials are an audit history, not equally reproducible source releases.',
        '', '## Existing WT workflow and execution',
        '', 'All139 WT candidates were run through the original and both repaired alternatives in a separate regression folder. The standalone methods returned139 original,40 traditional and81 AI measurements. These are unapproved algorithm proposals, not new biological observations or a revised accepted dataset. Previously excluded crops remain excluded in the existing research workflow. The established90 retained/49 excluded/57 group-day photographic hues and536 observation identifiers are preserved.',
        '', 'Both alternative notebooks were executed and saved with fresh Jupyter kernels using `D:\\Connor\'s_Drive\\Codex_Editing\\.venv\\Scripts\\python.exe`. `notebook_execution.json` records interpreter, execution counts, timing and notebook hashes. Both saved notebooks contain their actual figure outputs, and those figures were inspected. Execution is local CPU inference; no paid service, training claim or global trust setting changed.',
        '', 'The13 focused tests cover actual pretrained inference, preprocessing parity, repeatability, target identity, clipped sources without a manual hint, touching/separate fruit, elongated/off-center selection, exclusions, glare, original HSV, circular wraparound, invalid color coverage, signature changes, and weight-cache identity. The19 WT integration tests preserve the source/measurement relationships. Program execution and passing tests do not substitute for reference-boundary evaluation.',
        '', '## Reading the outputs',
        '', 'Open `final_review/index.html` for the53-image comparison. Green is the independent reference, orange the original, blue the traditional method and magenta the AI. Rejected candidates remain visible when available. Use each method’s native-overlay link to inspect the boundary without overlapping colors; previews resize only the display. `runs/heldout_final/review/index.html` gives the held-out comparison alone. Individual directories include masks, valid-pixel masks, rejection reasons, GC seeds and saliency diagnostics when that stage was reached.',
        '', 'For a new photo, inspect the full fruit boundary before interpreting its hue. Provide a point inside the intended fruit and a loose box that includes its visible body plus surrounding background. Use excluded_skin_mask for an identified calyx/scar; do not reshape the geometric body to force the desired hue. A known clipped or occluded source can be explicitly rejected with source_complete=False. Every new result carries review_required=True and a new image/mask/configuration signature; old approvals are never automatically transferred.',
        '', '## Remaining limits',
        '', 'The traditional method is too conservative for unattended cluttered-scene use. Pretrained saliency remains a foreground prior, not tomato/avocado recognition. Low-resolution skin, dark avocado hue, touching fruit, occluding leaves, calyx and mixed food remain difficult. A small bright patch can have a plausible and stable hue, as the remaining development failure demonstrates. The current evidence supports assisted research inspection, not automatic dataset admission or universal fruit-boundary accuracy.',
        '', 'Further work should use a separately annotated collection of complete, uncut fruit spanning green/yellow/orange/red tomatoes, dark/green avocados and real acquisition conditions. Acquire source-session identities and expert-reviewed boundaries; add fresh evaluation sources before any further tuning. Do not tune against the19 held-out images or promote synthetic photos/central hue agreement into segmentation ground truth.',
        '', '## Primary references',
        '', '- [LVIS dataset paper](https://openaccess.thecvf.com/content_CVPR_2019/papers/Gupta_LVIS_A_Dataset_for_Large_Vocabulary_Instance_Segmentation_CVPR_2019_paper.pdf) and [official API](https://github.com/lvis-dataset/lvis-api).',
        '- [rembg2.0.57 U2NETP output](https://github.com/danielgatis/rembg/blob/v2.0.57/rembg/sessions/u2netp.py) and [input preprocessing](https://github.com/danielgatis/rembg/blob/v2.0.57/rembg/sessions/base.py).',
        '- [OpenCV GrabCut](https://docs.opencv.org/4.x/d8/d83/tutorial_py_grabcut.html).',
        '- Local specification: `image_detection/All_Detector_Fix_Notes.md`; per-image original URLs, creator credits and licenses are in the manifests, not inferred from the dataset name.',
        '', 'Reproduce the relevant checks from the project root with `.venv\\Scripts\\python.exe -m unittest discover -s tests -p test_detector_repairs.py`, the corresponding `test_wt_image_integration.py`, and `scripts/audit_detector_repair.py integrity`. The audit/evaluation scripts refuse to overwrite frozen runs. Do not rerun `repair_image_detectors.py apply` merely to view the notebooks: it rebuilds the two authorized alternatives and clears their saved outputs.']
    (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')


if __name__=='__main__':main()
