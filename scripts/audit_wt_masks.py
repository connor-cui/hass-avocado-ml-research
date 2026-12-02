"""Snapshot and inspect the published-photo measurements without changing sources."""
from __future__ import annotations

import argparse
import ast
import difflib
from datetime import datetime, timezone
import json
import html
from pathlib import Path
import shutil

import cv2
import numpy as np
from PIL import Image, ImageDraw

import process_wt_images as wt

AUDIT = wt.OUT / "contour_audit_20261025"


def snapshot():
    before = AUDIT / "before"
    if before.exists():
        raise FileExistsError("Keep the first audit baseline; do not replace it.")
    before.mkdir(parents=True)
    paths = [wt.MANIFEST, wt.ROOT / "data/metadata/wt_image_review.json",
             wt.ROOT / "scripts/process_wt_images.py", wt.ROOT / "scripts/build_wt_workbook.mjs",
             wt.ROOT / "tests/test_wt_image_integration.py",
             wt.ROOT / "data/experimental/Ethylene_Integrated_536_With_Hue.xlsx"]
    paths += [wt.OUT / name for name in (
        "enriched_observations.json", "per_image_measurements.json", "execution.json",
        "image_rejections.json", "review_cycles.json", "README.md", "workbook_integrity.json")]
    records = []
    for path in paths:
        relative = path.relative_to(wt.ROOT)
        destination = before / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        records.append(dict(path=relative.as_posix(), sha256=wt.digest(path)))
    wt.write_json(AUDIT / "before_hashes.json", dict(
        created_at_utc=datetime.now(timezone.utc).isoformat(), files=records))


def preview():
    """Show original pixels next to refined boundaries; never replace review decisions."""
    crops = wt.read_json(wt.MANIFEST)["crops"]
    records = []
    for start in range(0, len(crops), 12):
        page = Image.new("RGB", (1600, 1040), "white")
        draw = ImageDraw.Draw(page)
        for offset, crop in enumerate(crops[start:start+12]):
            number = start + offset
            image = cv2.cvtColor(np.array(Image.open(wt.ROOT / crop["crop_path"]).convert("RGB")), cv2.COLOR_RGB2BGR)
            guide = wt.outline_mask(crop, image.shape)
            body = wt.refine_body(image, guide, crop)
            overlay = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            contours, _ = cv2.findContours(body.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(overlay, contours, -1, (255, 0, 255), 1)
            x, y = offset % 4 * 400, offset // 4 * 345
            for col, pixels in enumerate([cv2.cvtColor(image, cv2.COLOR_BGR2RGB), overlay]):
                tile = Image.fromarray(pixels)
                ratio = min(190/tile.width, 240/tile.height)
                tile = tile.resize((round(tile.width*ratio), round(tile.height*ratio)), Image.Resampling.NEAREST)
                page.paste(tile, (x + col*200, y+35))
            draw.text((x+3,y+2), f"{number+1}: {crop['study']} {crop['group_id']} d{crop['day']:g}", fill="black")
            draw.text((x+3,y+281), f"{crop['crop_id'].split('_')[-1]}  {image.shape[1]}x{image.shape[0]} original pixels", fill="black")
            records.append(dict(crop_id=crop["crop_id"], number=number+1,
                                guide_area=int(guide.sum()), contour_area=int(body.sum()),
                                preview=f"contour_preview_{start//12+1:02d}.png"))
        page.save(AUDIT / f"contour_preview_{start//12+1:02d}.png")
    wt.write_json(AUDIT / "candidate_contours.json", records)


def adopt_review():
    """Bind the completed visual decisions to actual masks, code and crop inputs."""
    crops = wt.read_json(wt.MANIFEST)["crops"]
    measured = {r["crop_id"]:r for r in wt.read_json(wt.OUT / "per_image_measurements.json")["images"]}
    decisions = wt.read_json(AUDIT / "annotation_decisions.json")
    expected = {r["crop_id"] for r in decisions if not r["exclusion"]}
    if set(measured) != expected or len(expected) != 94:
        raise ValueError("Masks differ from the explicitly reviewed 94-image decision set")
    reviews = {}
    for crop in crops:
        row = measured.get(crop["crop_id"])
        decision = dict(status="reviewed" if row else "excluded",
                        input_signature=wt.review_signature(crop),
                        reviewed_at_utc=datetime.now(timezone.utc).isoformat(),
                        decision=crop.get("review_exclusion") or (
                            "Original and overlay inspected. Skin square accepted as a photographic proxy. Soft edges and upper boundaries beneath stems remain approximate."))
        if row:
            body = np.array(Image.open(wt.ROOT / row["fruit_mask_path"])) > 0
            valid = np.array(Image.open(wt.ROOT / row["valid_mask_path"])) > 0
            decision.update(body_mask_sha256=wt.mask_digest(body),
                            valid_mask_sha256=wt.mask_digest(valid),visual_record=row["inspection_path"])
        reviews[crop["crop_id"]] = decision
    wt.write_json(wt.ROOT / "data/metadata/wt_image_review.json",dict(
        review_scope="139 candidate crops inspected; 94 accepted,45 excluded. Manual boundaries are not independent segmentation ground truth.",images=reviews))


def publish():
    """Reconcile coverage and produce the complete inline spreadsheet payload."""
    observations = wt.read_json(wt.OUT / "enriched_observations.json")["observations"]
    before = wt.read_json(AUDIT / "before/results/image_detection/wt_research/enriched_observations.json")["observations"]
    prior = {r["measurement_id"]:r for r in before}
    images = wt.read_json(wt.OUT / "per_image_measurements.json")["images"]
    rejected = wt.read_json(wt.OUT / "image_rejections.json")["images"]
    crops = {c["crop_id"]:c for c in wt.read_json(wt.MANIFEST)["crops"]}
    paired = [r for r in observations if r["hue_opencv"] is not None]
    if len(paired) != 60 or len(images) != 94 or not all(r["masks_reviewed"] for r in images):
        raise ValueError("Publish only the fully reviewed 60-row/94-photo result")
    targets = [r for r in observations if r["hue_opencv"] is not None or prior[r["measurement_id"]]["hue_opencv"] is not None]
    changes = [dict(measurement_id=r["measurement_id"],dataset_id=r["dataset_id"],day=r["day"],
        old_hue=prior[r["measurement_id"]]["hue_opencv"],new_hue=r["hue_opencv"],
        old_photos=prior[r["measurement_id"]]["image_count"],new_photos=r["image_count"],
        reason=r["image_status"]) for r in targets]
    wt.write_json(AUDIT / "hue_changes.json",dict(rows=changes))
    wt.write_csv(AUDIT / "hue_changes.csv",changes)
    for name,key,field in [("dataset_image_audit","datasets","dataset_id"),
                           ("source_availability_audit","sources","study")]:
        report = wt.read_json(wt.OUT / (name+".json"))
        for record in report[key]:
            rows = [r for r in observations if r[field] == record[field]]
            matched = [r for r in rows if r["hue_opencv"] is not None]
            record.update(paired_hue_observations=len(matched),missing_hue_observations=len(rows)-len(matched),
                          matched_days=[r["day"] for r in matched],contour_audit="20261025-v2")
            if record.get("study") == "CHE22":
                record["inspection_outcome"] = "Original figure retained. Fourteen low-resolution/calyx-obscured crops excluded after stricter contour review.28 dates retained in separate cultivar/taxon series."
                if "figure_availability" in record:
                    record["figure_availability"] = "Fig1A:42 candidate photos,28 retained after contour review. Pennellii/peruvianum and two immature green fruit excluded."
        wt.write_json(wt.OUT / (name+".json"),report)
        wt.write_csv(wt.OUT / (name+".csv"),report[key])
    # Preserve superseded files outside the current accepted directory.
    accepted_ids = {r["crop_id"] for r in images}
    for crop in crops.values():
        if crop["crop_id"] in accepted_ids:
            continue
        directory = wt.OUT / "reviewed_masks" / crop["dataset_id"]
        for path in directory.glob(crop["crop_id"]+"_*.png"):
            destination = AUDIT / "superseded_review_files" / crop["dataset_id"] / path.name
            destination.parent.mkdir(parents=True,exist_ok=True)
            if not destination.exists():
                path.rename(destination)
    gallery = ['<!doctype html><meta charset="utf-8"><title>Tomato mask review</title>',
        '<style>body{font:16px Arial;max-width:1200px;margin:30px auto}article{border-top:1px solid #aaa;padding:20px 0}img{image-rendering:pixelated;max-width:100%;min-height:180px}code{word-break:break-all}</style>',
        '<h1>Tomato mask review</h1><p>Left: original crop. Middle: magenta body boundary, yellow square, red excluded skin regions, cyan measured pixels. Right: original pixels used for hue.</p>',
        '<p>Soft edges and upper boundaries beneath stems remain approximate. 45 candidates are excluded from the numerical results.</p>']
    for row in images:
        rel = Path(row["inspection_path"]).relative_to(wt.OUT.relative_to(wt.ROOT)).as_posix()
        gallery.append(f'<article><h2>{html.escape(row["dataset_id"])} day {row["day"]:g}</h2><p><code>{html.escape(row["crop_id"])}</code><br>H={row["hue_opencv"]:.4f}, {row["valid_pixels"]} pixels. {html.escape(row["contour_method"])}</p><img src="{rel}"></article>')
    gallery.append('<h1>Excluded candidates</h1>')
    for row in rejected:
        crop = crops[row["crop_id"]]
        rel = Path('../../..') / crop["crop_path"]
        gallery.append(f'<article><h2>{html.escape(crop["dataset_id"])} day {crop["day"]:g}</h2><p>{html.escape(row["reason"])}</p><img src="{rel.as_posix()}"></article>')
    (wt.OUT / "mask_review.html").write_text('\n'.join(gallery),encoding='utf-8')
    prompt = '''Update my complete 536-observation ethylene spreadsheet using the audited photographic hue values below. Apply these edits directly in the spreadsheet editor.

Use the main observation table (Integrated_Data in the local workbook). Match each row by its exact ECLN Measurement ID. In the local workbook Measurement ID is M, Dataset ID is L, day is B, ethylene is C, and Hue Angle is K. Locate columns by their headers in other editors rather than assuming column letters.

If Measurement ID is absent, use an exact, unique ECLN ID already embedded in that row's Notes. Never infer identity from fruit name, day or row order alone. If an ID is missing or duplicated, or its dataset/day/ethylene disagrees with this table, report that specific conflict and leave that row untouched. Dataset IDs must match when present.

HueAngle below is the fractional circular mean of OpenCV uint8 HSV H on [0,180). Store it as a number and display two decimal places. Do not multiply by two or label it CIELAB/ColorQuest hue degrees. Put this scale once in the existing method/units note.

Replace Hue Angle for every listed ID. CLEAR means clear the old hue cell to a real blank, never write zero or the word CLEAR. Set Image Match to the supplied value. Append the QC text once to the existing image-QC field, or to Notes if no separate field exists, preserving original notes. Put the source URL in the existing image-source field when available. Ethylene below is only an identity cross-check and must not overwrite a measured value.

Preserve every original fruit, day, ethylene, temperature, uncertainty, reference, treatment, time origin and ECLN ID. Do not change models, the embedded five cherry-tomato reference values, raw-source sheets or unlisted hue cells. Do not interpolate missing hues.

There are 74 existing IDs below: 60 retained hues and 14 explicit removals. The 60 values summarize 94 accepted photographs. Photos counts images/views, not independent biological replicates. These are photographic group/day proxies. Uncertain boundaries or calyx obstruction leave a blank hue.

For CLEAR rows, also clear the previous derived Image Source entry. Preserve the original bibliographic reference. For retained rows, use the supplied source URL in Image Source. Set Photos to the supplied count if that field exists.

If Image_Results exists, refresh it from the updated observations and remove the 14 now-blank IDs from that derived view. Avoid duplicates. Show ethylene with enough precision to preserve small nonzero values such as 0.004. Report matched, updated, cleared and conflicting row counts when finished.

```tsv
MeasurementID\tDatasetID\tDay\tEthylene_check_only\tHueAngle\tPhotos\tImageMatch\tImageQC\tSourceURL'''
    lines = [prompt]
    for row in targets:
        hue = "CLEAR" if row["hue_opencv"] is None else repr(row["hue_opencv"])
        match = row["image_match_class"]
        qc = row["image_status"].replace('\t',' ').replace('\n',' ')
        lines.append('\t'.join(map(str,[row["measurement_id"],row["dataset_id"],f'{row["day"]:g}',
            repr(row["ethylene"]),hue,row["image_count"],match,qc,row["source_url"]])))
    lines += ["```","","Verify that all 74 IDs occur exactly once, all non-conflicting values agree with this payload, and all 14 CLEAR cells are blank. Preserve the 536 original observations. Report incomplete edits rather than guessing."]
    (wt.OUT / "SPREADSHEET_EDITOR_PROMPT.md").write_text('\n'.join(lines),encoding='utf-8')
    history = wt.read_json(wt.OUT / "review_cycles.json")
    additions = history.setdefault("subsequent_audits",[])
    revision = "20261025-contour-v2"
    if not any(r.get("revision")==revision for r in additions):
        additions.append(dict(revision=revision,completed_at_utc=datetime.now(timezone.utc).isoformat(),
            trigger="User identified implausible fruit masks",candidate_photos=139,
            accepted_photos=94,rejected_photos=45,paired_rows=60,removed_hue_rows=14,
            corrections=["Separate outer geometry from skin exclusions",
                         "Keep white highlights in geometry while excluding glare from color",
                         "Reject clipped, calyx-obscured or partial-patch contours",
                         "Bind reviews to complete inputs, code and actual mask hashes",
                         "Update exact ECLN joins and clear unsupported previous hues"],
            limits="Approximate visible boundaries and uncontrolled publication lighting; no independent segmentation ground truth"))
        wt.write_json(wt.OUT / "review_cycles.json",history)
    coverage=[]
    paths=[wt.ROOT/p for p in (
        'scripts/process_wt_images.py','scripts/fetch_wt_sources.py',
        'scripts/extract_integrated_pdf.py','scripts/build_wt_workbook.mjs',
        'scripts/audit_wt_masks.py','tests/test_wt_image_integration.py')]
    paths += [wt.ROOT/'image_detection'/p for p in wt.DETECTORS.values()]
    for path in paths:
        entry=dict(path=path.relative_to(wt.ROOT).as_posix(),sha256=wt.digest(path),
                   review='Complete textual logic review; not a test coverage percentage')
        sources=[(None,path.read_text(encoding='utf8'))]
        if path.suffix=='.ipynb':
            sources=[(i,''.join(c['source'])) for i,c in enumerate(wt.read_json(path)['cells']) if c['cell_type']=='code']
        units=[]
        for cell,text in sources:
            unit=dict(code_cell_index=cell,line_count=len(text.splitlines()),
                      reviewed_line_range=[1,len(text.splitlines())])
            if path.suffix!='.mjs':
                tree=ast.parse(text)
                unit['functions']=[dict(name=n.name,start=n.lineno,end=n.end_lineno) for n in ast.walk(tree)
                                   if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
            units.append(unit)
        entry['units']=units
        coverage.append(entry)
    wt.write_json(AUDIT/'code_review_coverage.json',dict(
        scope='WT photograph extraction, source matching, hue integration and spreadsheet update. Mechanistic model code unchanged.',files=coverage))
    differences=[]
    for name in ('scripts/process_wt_images.py','scripts/build_wt_workbook.mjs','tests/test_wt_image_integration.py'):
        previous=(AUDIT/'before'/name).read_text(encoding='utf8').splitlines(keepends=True)
        current=(wt.ROOT/name).read_text(encoding='utf8').splitlines(keepends=True)
        differences.extend(difflib.unified_diff(previous,current,fromfile='before/'+name,tofile='after/'+name))
    (AUDIT/'source_changes.diff').write_text(''.join(differences),encoding='utf8')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["snapshot", "preview", "adopt-review", "publish"])
    args = parser.parse_args()
    AUDIT.mkdir(parents=True, exist_ok=True)
    {"snapshot":snapshot,"preview":preview,"adopt-review":adopt_review,"publish":publish}[args.action]()
