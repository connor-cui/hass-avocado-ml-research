"""Reproduce WT figure crops, detector comparisons, and reviewed hue observations.

Run from the project root with .venv/Scripts/python.exe scripts/process_wt_images.py.
Source downloads and workbook authoring are separate; this command is offline.
"""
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

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/image_detection/wt_research"
MANIFEST = ROOT / "data/metadata/wt_fruit_crops.json"
INVENTORY = ROOT / "data/metadata/wt_observation_inventory.json"
DETECTORS = {
    "original": "Image_Detection_Final.ipynb",
    "traditional": "Image_Detection_Traditional_Improved.ipynb",
    "ai": "Image_Detection_AI_Improved.ipynb",
}
cv2.setNumThreads(1)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, payload):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8")


def write_csv(path, rows):
    if not rows:
        raise ValueError("Refuse to write an empty observation table without a schema.")
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with Path(path).open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v) if isinstance(v, (list, dict)) else v
                             for k, v in row.items()})


def load_detectors():
    """Load definitions, leaving notebook images, outputs, and augmentation untouched."""
    methods = {}
    for key, filename in DETECTORS.items():
        path = ROOT / "image_detection" / filename
        cells = ["".join(c["source"]) for c in read_json(path)["cells"]
                 if c["cell_type"] == "code"]
        namespace = {"np": np, "cv2": cv2}
        if key == "original":
            tree = ast.parse("\n".join(cells))
            tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
            exec(compile(tree, str(path), "exec"), namespace)
        else:
            # Each alternative keeps its API and segmentation definitions in cell one.
            exec(compile(cells[0], str(path), "exec"), namespace)
        methods[key] = namespace
    return methods


def validate_pair(crop, observation):
    for field in ("measurement_id", "dataset_id", "group_id", "study", "day",
                  "cultivar", "treatment", "time_origin", "source_url"):
        if crop[field] != observation[field]:
            raise ValueError(f"{crop['crop_id']}: conflicting {field}")
    if observation["scope"] != "whole-fruit tomato control":
        raise ValueError("This image workflow does not join treated fruit, tissue, or avocado.")
    if not all(crop[k] for k in ("caption_check", "methods_check", "row_check")):
        raise ValueError("All three scientific identity checks must pass.")
    if crop["match_class"] not in ("Same group and day", "Exact individual match"):
        raise ValueError("Representative or unmatched photographs cannot populate Hue Angle.")
    if crop["exact_individual"]:
        raise ValueError("No source in this acquisition establishes individual fruit identity.")


def outline_mask(crop, shape):
    """Rasterize the isolation guide. Skin exclusions never change body geometry."""
    h, w = shape[:2]
    points = np.asarray(crop["visible_body_outline_percent"], dtype=float)
    if points.shape[1:] != (2,) or len(points) < 3 or not np.isfinite(points).all():
        raise ValueError("Invalid reviewer outline")
    if np.any(points < 0) or np.any(points > 100):
        raise ValueError("Outline coordinates must lie within the crop.")
    points = np.rint(points * [(w-1)/100, (h-1)/100]).astype(np.int32)
    mask = np.zeros((h, w), np.uint8)
    cv2.fillPoly(mask, [points], 255)
    return mask > 0


def exclusion_mask(crop, shape):
    """Keep calyx/scar exclusions separate from the outer fruit boundary."""
    h, w = shape[:2]
    mask = np.zeros((h, w), np.uint8)
    for polygon in crop.get("excluded_regions_percent", []):
        points = np.asarray(polygon, dtype=float)
        if (points.ndim != 2 or points.shape[1] != 2 or len(points) < 3
                or not np.isfinite(points).all() or np.any(points < 0) or np.any(points > 100)):
            raise ValueError("Invalid skin-exclusion polygon")
        points = np.rint(points * [(w-1)/100, (h-1)/100]).astype(np.int32)
        cv2.fillPoly(mask, [points], 255)
    return mask > 0


def refine_body(image, guide, crop):
    """Refine a reviewed location using actual foreground/background RGB edges.

    The guide initializes GrabCut rather than cutting the picture into an ellipse.
    A narrow search band limits jumps to touching fruit. Ambiguous cases still
    need visual review; no roundness score proves that a contour follows skin.
    """
    if "reviewed_body_polygon_percent" in crop:
        manual = dict(crop, visible_body_outline_percent=crop["reviewed_body_polygon_percent"])
        return outline_mask(manual, image.shape)
    if "body_top_cap_percent" in crop or crop["study"] == "CHE17":
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        # The Chen panel has a black background. Bright white glare is still
        # fruit geometry: saturation filtering belongs only in skin sampling.
        foreground = (hsv[:,:,2] > 40).astype(np.uint8) if crop["study"] == "CHE22" else (
            (hsv[:,:,1] > 40) & (hsv[:,:,2] > 40)).astype(np.uint8)
        foreground = cv2.morphologyEx(foreground,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
        foreground = cv2.morphologyEx(foreground,cv2.MORPH_OPEN,
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
        if "body_top_cap_percent" in crop:
            foreground[:round(crop["body_top_cap_percent"]*(image.shape[0]-1)/100)] = 0
        contours, _ = cv2.findContours(foreground, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            raise ValueError("No fruit contour after the reviewed upper boundary")
        selected = np.zeros(guide.shape, np.uint8)
        # Area alone can choose a larger neighboring fruit or bright panel.
        candidates = []
        for contour in contours:
            component = np.zeros(guide.shape, np.uint8)
            cv2.drawContours(component, [contour], -1, 1, -1)
            candidates.append((int((guide & (component > 0)).sum()), component))
        overlap, selected = max(candidates, key=lambda item: item[0])
        if overlap == 0:
            raise ValueError("No foreground component overlaps the reviewed fruit")
        return selected > 0
    radius = max(2, round(min(image.shape[:2]) * .07))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*radius+1, 2*radius+1))
    outer = cv2.dilate(guide.astype(np.uint8), kernel) > 0
    distance = cv2.distanceTransform(guide.astype(np.uint8), cv2.DIST_L2, 5)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    core = (distance > .45*distance.max()) & (hsv[:,:,1] > 40) & (hsv[:,:,2] > 40)
    core &= ~exclusion_mask(crop, image.shape)
    if core.sum() < 10 or (~outer).sum() < 10:
        raise ValueError("Too few foreground/background seeds for contour refinement")
    labels = np.full(guide.shape, cv2.GC_BGD, np.uint8)
    labels[outer] = cv2.GC_PR_BGD
    labels[guide] = cv2.GC_PR_FGD
    labels[core] = cv2.GC_FGD
    cv2.setRNGSeed(2026)
    cv2.grabCut(image, labels, None, np.zeros((1,65), np.float64),
                np.zeros((1,65), np.float64), 5, cv2.GC_INIT_WITH_MASK)
    foreground = np.isin(labels, [cv2.GC_FGD, cv2.GC_PR_FGD]).astype(np.uint8)
    contours, _ = cv2.findContours(foreground, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError("No foreground contour after refinement")
    # Select the component overlapping the seeded interior, never a nearby fruit.
    choices = []
    for contour in contours:
        mask = np.zeros(guide.shape, np.uint8)
        cv2.drawContours(mask, [contour], -1, 1, -1)
        choices.append((int((core & (mask > 0)).sum()), mask))
    overlap, selected = max(choices, key=lambda item:item[0])
    if overlap < .9*core.sum():
        raise ValueError("Contour lost the intended fruit's seeded interior")
    return selected > 0


def review_signature(crop):
    # Every annotation and identity field matters, including explicit exclusions.
    payload = dict(crop=crop, recipe_sha256=digest(__file__))
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def mask_digest(mask):
    return hashlib.sha256(np.asarray(mask,dtype=np.uint8).tobytes()).hexdigest()


def reviewed_measurement(image, body, detector, excluded=None):
    """Place the existing shifted square from body geometry, then sample skin.

    Excluding a calyx changes the sampled pixels, never the body centroid, area,
    or square. The protected original notebook is left untouched. Its square
    formula (divisor 3.5, downward shift 0.10) and circular mean are retained here.
    """
    if body.shape != image.shape[:2] or not body.any():
        raise ValueError("Empty or mismatched fruit boundary")
    contours, _ = cv2.findContours(body.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if len(contours) != 1:
        raise ValueError("Fruit body must be a single connected contour")
    contour = contours[0]
    moments = cv2.moments(contour)
    if body[0].any() or body[-1].any() or body[:, 0].any() or body[:, -1].any():
        raise ValueError("Fruit boundary touches the crop edge; enlarge or review the crop")
    if moments['m00'] <= 0:
        raise ValueError("Fruit contour has zero area")
    x, y, width, height = cv2.boundingRect(contour)
    cx = int(moments['m10']/moments['m00'])
    cy = int(moments['m01']/moments['m00']) + int(.10*height)
    half = max(1, int(np.sqrt(cv2.contourArea(contour)/3.5))//2)
    x1,y1,x2,y2 = max(cx-half,x),max(cy-half,y),min(cx+half,x+width),min(cy+half,y+height)
    if x2 <= x1 or y2 <= y1:
        raise ValueError("Analysis square has no area")
    if excluded is None:
        excluded = np.zeros_like(body)
    if excluded.shape != body.shape:
        raise ValueError("Skin exclusion has the wrong shape")
    # A one-pixel interior margin reduces blended edge/background pixels.
    fruit = cv2.erode(body.astype(np.uint8), np.ones((3,3),np.uint8)) > 0
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    usable = fruit & ~excluded & (s > 40) & (v > 40)
    if not usable.any():
        raise ValueError("No usable original fruit pixels")
    threshold = np.percentile(v[usable], 96)
    valid = usable & (v <= threshold)
    region = np.zeros_like(valid)
    region[y1:y2, x1:x2] = True
    valid &= region
    coverage = float(valid.sum()/((x2-x1)*(y2-y1)))
    if valid.sum() < 30 or coverage < .15:
        raise ValueError("Too little unambiguous skin remains in the analysis square")
    angles = h[valid] * (2*np.pi/180)
    concentration = float(np.hypot(np.sin(angles).mean(), np.cos(angles).mean()))
    if concentration < .35:
        raise ValueError("Broad hue mixture requires further image review")
    return dict(hue_opencv=detector["circular_hue_mean"](h[valid]),
                valid_pixels=int(valid.sum()), roi=[x1,y1,x2,y2],
                contour_area=float(cv2.contourArea(contour)), valid_roi_fraction=coverage,
                hue_resultant_length=concentration,
                hue_mix_warning=concentration < .8,
                saturation=float(s[valid].mean()), value=float(v[valid].mean()),
                glare_cutoff=float(threshold), fruit_mask=body.copy(), valid_mask=valid)


def scalar_result(measurement):
    return {k: (v.item() if isinstance(v, np.generic) else list(v) if isinstance(v, tuple) else v)
            for k, v in measurement.items() if k not in ("fruit_mask", "valid_mask")}


def compare_crop(image, crop, methods, body):
    """Approximate outline agreement is a diagnostic, not a ground-truth score."""
    results = []
    for method, detector in methods.items():
        record = dict(crop_id=crop["crop_id"], method=method)
        started = time.perf_counter()
        try:
            measurement = detector["measure_hue"](image, return_masks=True)
            predicted = measurement["fruit_mask"]
            record.update(scalar_result(measurement), status="ok",
                          outline_iou=float(np.logical_and(predicted, body).sum() /
                                            np.logical_or(predicted, body).sum()),
                          roi_body_fraction=float(body[measurement["valid_mask"]].mean()))
            folder = OUT / "raw_masks_current" / method
            folder.mkdir(parents=True, exist_ok=True)
            for field in ("fruit_mask", "valid_mask"):
                Image.fromarray(measurement[field].astype(np.uint8)*255).save(
                    folder / f"{crop['crop_id']}_{field}.png")
        except (ValueError, RuntimeError, cv2.error) as error:
            record.update(status="rejected", error=f"{type(error).__name__}: {error}")
        record["seconds"] = time.perf_counter()-started
        results.append(record)
    return results


def save_visual(crop, image, body, result):
    folder = OUT / ("rejected_masks" if crop.get("review_exclusion") else "reviewed_masks") / crop["dataset_id"]
    folder.mkdir(parents=True, exist_ok=True)
    paths = {}
    for field, mask in (("outline", body), ("fruit", result["fruit_mask"]),
                        ("exclusion", exclusion_mask(crop, image.shape)),
                        ("valid", result["valid_mask"])):
        path = folder / f"{crop['crop_id']}_{field}.png"
        Image.fromarray(mask.astype(np.uint8)*255).save(path)
        paths[field+"_mask_path"] = path.relative_to(ROOT).as_posix()
    original = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    rgb = original.copy()
    contours, _ = cv2.findContours(body.astype(np.uint8), cv2.RETR_EXTERNAL,
                                  cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(rgb, contours, -1, (255, 0, 255), 1)
    x1,y1,x2,y2 = result["roi"]
    cv2.rectangle(rgb, (x1,y1), (x2-1,y2-1), (255,190,0), 1)
    # Draw exclusion edges separately; they are not holes in the fruit contour.
    excluded_contours, _ = cv2.findContours(exclusion_mask(crop,image.shape).astype(np.uint8),
                                          cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(rgb, excluded_contours, -1, (230,60,40), 1)
    rgb[result["valid_mask"]] = (rgb[result["valid_mask"]]*.4 +
                                   np.array([0, 220, 255])*.6).astype(np.uint8)
    path = folder / f"{crop['crop_id']}_overlay.png"
    Image.fromarray(rgb).save(path)
    paths["overlay_path"] = path.relative_to(ROOT).as_posix()
    selected = np.full_like(original, 240)
    selected[result["valid_mask"]] = original[result["valid_mask"]]
    panel = Image.fromarray(np.concatenate([original, rgb, selected], axis=1))
    panel_path = folder / f"{crop['crop_id']}_inspection.png"
    panel.save(panel_path)
    paths["inspection_path"] = panel_path.relative_to(ROOT).as_posix()
    return paths


def circular_summary(values, circular_mean):
    values = np.asarray(values, dtype=float)
    angle = values*(2*np.pi/180)
    return dict(hue_opencv=circular_mean(values),
                between_photo_resultant=float(np.hypot(np.sin(angle).mean(),
                                                      np.cos(angle).mean())),
                photo_count=len(values))


def save_contact_sheets(measured):
    # Old pages remain audit history, but must not look like current acceptance.
    current_pages = []
    for start in range(0, len(measured), 15):
        page = Image.new("RGB", (1250, 750), "white")
        draw = ImageDraw.Draw(page)
        for offset, row in enumerate(measured[start:start+15]):
            x, y = offset % 5 * 250, offset // 5 * 250
            tile = Image.open(ROOT / row["overlay_path"])
            ratio = min(220/tile.width, 190/tile.height)
            tile = tile.resize((int(tile.width*ratio), int(tile.height*ratio)))
            page.paste(tile, (x, y+25))
            draw.text((x+3, y+3), f"{start+offset+1} {row['study']} {row['group_id']} day {row['day']:g}", fill="black")
            draw.text((x+3, y+219), f"H={row['hue_opencv']:.2f}; {row['valid_pixels']} pixels", fill="black")
            delta = row["outline_sensitivity_max_H"]
            label = "not measurable" if delta is None else f"{delta:.2f} H"
            draw.text((x+3, y+234), "Outline +/-1px: " + label, fill="black")
        name = f"reviewed_contact_{start//15+1:02d}.png"
        page.save(OUT / name)
        current_pages.append(name)
    write_json(OUT / "current_contact_sheets.json", dict(
        pages=current_pages, count=len(measured),
        legend="Magenta: visible body boundary; yellow: square; red: skin exclusions; cyan: measured pixels. Upper Chen edges beneath stems are approximate.",
        note="Only listed pages belong to the current run; older unlisted pages are superseded."))


def save_summary_plots(observations):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cherry = sorted((r for r in observations if r["dataset_id"] == "CHE17-PDF-I01-control"),
                    key=lambda r:r["day"])
    fig, axes = plt.subplots(2, 1, figsize=(8,7), sharex=True)
    axes[0].plot([r["day"] for r in cherry], [r["ethylene"] for r in cherry], "o-", color="#236B8E")
    axes[0].set(ylabel="Ethylene emission (µL/kg/h)", title="Cherry tomato: gas release and photographed skin color")
    axes[1].plot([r["day"] for r in cherry], [r["hue_opencv"] for r in cherry], "o-", color="#B94C31")
    axes[1].set(ylabel="Hue Angle (OpenCV H)", xlabel="Days after air-control treatment", xticks=[0,3,5,7,9])
    for ax in axes:
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y", alpha=.18)
    fig.text(.12,.012,"Top: emission rises, then falls. Below: these photographs move toward red as H falls.\n"
             "Dots mark sampling dates; lines are visual guides.\n"
             "The photographs do not identify the exact fruit used for the gas measurements.",fontsize=9)
    fig.tight_layout(rect=[0,.11,1,1])
    fig.savefig(OUT / "cherry_hue_and_ethylene.png", dpi=180)
    plt.close(fig)
    controls = [r for r in observations if r["scope"] == "whole-fruit tomato control"]
    series = {}
    for row in controls:
        series.setdefault(row["dataset_id"], []).append(row)
    labels = {
        "CHE22-PDF-AC":"Chen: Ailsa Craig", "CHE22-PDF-M82":"Chen: M82",
        "CHE22-PDF-MM":"Chen: Moneymaker", "CHE22-EXP-006":"Chen: cerasiforme",
        "CHE22-EXP-007":"Chen: pimpinellifolium", "CHE22-PDF-PEN":"Chen: pennellii",
        "CHE22-PDF-PER":"Chen: peruvianum", "TOB21-EXP-001":"Tobaruela: Micro-Tom",
        "TOB21-EXP-002":"Tobaruela: Sweet Grape", "MOU16-EXP-004":"Mou: XinTaiyang",
        "MIT23-PDF-20C-control":"Mitalo: Micro-Tom at 20°C", "SAL23-PDF-open-control":"Salas-Sanjuán: Rojito",
        "CHE17-PDF-I01-control":"Cherry tomato (2017)", "YOK09-PDF-WT-no1MCP":"Yokotani: Ailsa Craig",
        "HUA22-PDF-I03-WT":"Huang: Micro-Tom WT", "APR25-PDF-I06-WT":"Aprilyanto: WT",
        "VEL20-EXT-WT":"Velázquez-López: TA234", "VIC24-EXP-009":"Vichi: Panarea"}
    keys = sorted(series, key=lambda k:(-sum(r["hue_opencv"] is not None for r in series[k]), k))
    paired = [sum(r["hue_opencv"] is not None for r in series[k]) for k in keys]
    missing = [len(series[k])-n for k,n in zip(keys,paired)]
    fig, ax = plt.subplots(figsize=(10,8))
    y = np.arange(len(keys))
    ax.barh(y, paired, color="#247F77", label="Accepted photo/day pairing")
    ax.barh(y, missing, left=paired, color="#DADFE3", label="Hue left blank")
    ax.set(yticks=y, yticklabels=[labels.get(k,k) for k in keys],
           xlabel="Number of existing observation dates", title=f"Photographic hue is available at {sum(paired)} of {len(controls)} identified control time points")
    ax.invert_yaxis()
    ax.spines[["top","right"]].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    fig.text(.14,.015,"A missing match, source-access gap or rejected skin region leaves a blank hue value.\n"
             "These bars count dates in each experimental series, not independent photographed fruit.",fontsize=9)
    fig.tight_layout(rect=[0,.07,1,1])
    fig.savefig(OUT / "image_coverage.png", dpi=180)
    plt.close(fig)


def load_wt_series(dataset_id, *, allow_photographic_proxies=False):
    """Load one series in memory, preserving group/time-origin and missingness.

    Defaults to no calibration observations: none of these published photographs
    are confirmed individual color measurements with calibrated lighting. Opt in
    explicitly to preliminary group/day photographic comparisons. OpenCV H is
    returned unchanged; converting to HSV degrees would require multiplying by 2.
    """
    rows = read_json(OUT / "enriched_observations.json")["observations"]
    selected = [r for r in rows if r["dataset_id"] == dataset_id]
    if not selected:
        raise KeyError(f"Unknown dataset ID: {dataset_id}")
    if any(r["scope"] != "whole-fruit tomato control" for r in selected):
        raise ValueError("Select a whole-fruit tomato control series.")
    if not allow_photographic_proxies:
        selected = [r for r in selected if r["quantitative_calibration_ready"]]
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true", help="Run all three raw-crop detectors again")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    crops = read_json(MANIFEST)["crops"]
    observations = read_json(INVENTORY)["observations"]
    index = {row["measurement_id"]: row for row in observations}
    if len(index) != len(observations) or len({c['crop_id'] for c in crops}) != len(crops):
        raise ValueError("Duplicate stable identifier")
    methods = load_detectors()
    review_path = ROOT / "data/metadata/wt_image_review.json"
    reviews = read_json(review_path).get("images", {}) if review_path.exists() else {}
    measured, comparison, rejected = [], [], []
    source_images, source_hashes = {}, {}
    for number, crop in enumerate(crops, 1):
        validate_pair(crop, index[crop["measurement_id"]])
        source = ROOT / crop["source_figure"]
        if source not in source_images:
            source_hashes[source] = digest(source)
            with Image.open(source) as opened:
                source_images[source] = opened.convert("RGB")
        if source_hashes[source] != crop["source_figure_sha256"]:
            raise ValueError("Source figure bytes changed after scientific review")
        bbox = crop["crop_bbox"]
        figure = source_images[source]
        if (len(bbox) != 4 or any(type(n) is not int for n in bbox) or
                not 0 <= bbox[0] < bbox[2] <= figure.width or
                not 0 <= bbox[1] < bbox[3] <= figure.height):
            raise ValueError("Crop extends outside the original figure")
        expected = figure.crop(bbox)
        path = ROOT / crop["crop_path"]
        # Refuse stale, edited, or resized crops; regenerate only if a crop is absent.
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            expected.save(path)
        with Image.open(path) as opened:
            saved = opened.convert("RGB")
        if saved.size != expected.size or not np.array_equal(saved, expected):
            raise ValueError(f"Crop differs from original figure: {crop['crop_id']}")
        if digest(path) != crop["crop_sha256"]:
            raise ValueError("Crop bytes changed after review")
        image = cv2.cvtColor(np.array(saved), cv2.COLOR_RGB2BGR)
        guide = outline_mask(crop, image.shape)
        if args.compare:
            comparison.extend(compare_crop(image, crop, methods, guide))
        try:
            body = refine_body(image, guide, crop)
            excluded = exclusion_mask(crop, image.shape)
            result = reviewed_measurement(image, body, methods["original"], excluded)
        except (ValueError, cv2.error) as error:
            rejected.append(dict(crop_id=crop["crop_id"], measurement_id=crop["measurement_id"],
                                 reason=str(error), crop_path=crop["crop_path"]))
            continue
        # Repeat the actual measurement; the same input must yield the same hue.
        repeated = reviewed_measurement(image, body, methods["original"], excluded)
        if result["hue_opencv"] != repeated["hue_opencv"]:
            raise AssertionError("Non-reproducible hue")
        # Small boundary changes probe annotation sensitivity without inventing SE/SD.
        variants = []
        for operation in (cv2.MORPH_ERODE, cv2.MORPH_DILATE):
            shifted = cv2.morphologyEx(body.astype(np.uint8), operation, np.ones((3,3), np.uint8)) > 0
            try:
                variants.append(reviewed_measurement(image, shifted, methods["original"], excluded)["hue_opencv"])
            except ValueError:
                pass
        delta = max((abs((h-result["hue_opencv"]+90) % 180-90) for h in variants), default=None)
        review = reviews.get(crop["crop_id"], {})
        reviewed = (review.get("status") == "reviewed" and
                    review.get("input_signature") == review_signature(crop) and
                    review.get("body_mask_sha256") == mask_digest(body) and
                    review.get("valid_mask_sha256") == mask_digest(result["valid_mask"]) and
                    not crop.get("review_exclusion") and len(variants) == 2)
        record = dict(crop, **scalar_result(result),
                      source_figure_sha256=source_hashes[source], crop_sha256=digest(path),
                      detector="Reviewed visible boundary; original square convention and original HSV pixels",
                      outline_sensitivity_max_H=delta,
                      outline_sensitivity_success_count=len(variants),
                      masks_reviewed=reviewed, **save_visual(crop, image, body, result))
        record["low_resolution_warning"] = min(image.shape[:2]) < 60 or result["valid_pixels"] < 100
        if crop.get("review_exclusion"):
            rejected.append(dict(crop_id=crop["crop_id"], measurement_id=crop["measurement_id"],
                                 reason=crop["review_exclusion"], crop_path=crop["crop_path"],
                                 overlay_path=record["overlay_path"], stage="visual quality review"))
        else:
            measured.append(record)
        if number % 10 == 0:
            print(f"Processed {number}/{len(crops)} reviewed crops", flush=True)
    if args.compare:
        write_json(OUT / "detector_comparison.json", comparison)
        write_csv(OUT / "detector_comparison.csv", comparison)
        write_json(OUT / "comparison_execution.json", dict(
            executed_at_utc=datetime.now(timezone.utc).isoformat(),
            python=os.sys.executable, image_count=len(crops),
            methods=list(methods), inference_attempts=len(comparison),
            manifest_sha256=digest(MANIFEST), recipe_sha256=digest(__file__),
            ai_weights_sha256=digest(ROOT / "data/models/u2netp/u2netp.onnx"),
            note="Actual local OpenCV DNN CPU inference; raw-crop comparisons precede manual isolation."))
    groups = {}
    for row in measured:
        if row["masks_reviewed"]:
            groups.setdefault(row["measurement_id"], []).append(row)
    enriched = []
    for original in observations:
        row = dict(original, hue_opencv=None, image_match_class="Unmatched",
                   image_count=0, image_source=None, quantitative_calibration_ready=False,
                   image_status="No verified photograph for this observation")
        photos = groups.get(row["measurement_id"], [])
        if photos:
            summary = circular_summary([r["hue_opencv"] for r in photos],
                                       methods["original"]["circular_hue_mean"])
            row.update(hue_opencv=summary["hue_opencv"],
                       image_match_class="Same group and day", image_count=len(photos),
                       image_source=photos[0]["source_figure"],
                       image_status="Reviewed photographic skin proxy; approximate boundary; exact assay fruit unconfirmed",
                       illustrative=any(p["illustrative"] for p in photos),
                       low_resolution_warning=any(p["low_resolution_warning"] for p in photos),
                       boundary_sensitivity_max_H=max((p["outline_sensitivity_max_H"] for p in photos
                                                       if p["outline_sensitivity_max_H"] is not None),default=None),
                       photo_resultant=summary["between_photo_resultant"])
            if row["low_resolution_warning"]:
                row["image_status"] += "; low-resolution photograph"
        elif row["study"] == "VIC24" and row["scope"] == "whole-fruit tomato control":
            row.update(image_match_class="Representative only",
                       image_status="Fig1b truss and Fig2 inset: exact harvest-day/truss pairing unestablished; hue left blank")
        elif any(c["measurement_id"] == row["measurement_id"] and c.get("review_exclusion") for c in crops):
            row["image_status"] = next(c["review_exclusion"] for c in crops
                                       if c["measurement_id"] == row["measurement_id"] and c.get("review_exclusion"))
        elif row["scope"] != "whole-fruit tomato control":
            row["image_status"] = row["scope"]
        elif row["study"] == "APR25":
            row.update(image_match_class="Representative only",
                       image_status="Stage-labeled WT photographs recovered; exact calendar-day pairing unestablished")
        elif row["study"] == "HUA22":
            row["image_status"] = "Source/figure retrieval gap; no reviewed image pixels available"
        elif row["study"] == "YOK09":
            row.update(image_match_class="Representative only",
                       image_status="Stage photographs do not establish the requested postharvest day")
        if row["hue_opencv"] is not None:
            row["verified_image_availability"] = "Yes: verified group/day photograph"
        elif row["image_match_class"] == "Representative only":
            row["verified_image_availability"] = "Representative only; no verified day match"
        elif row["scope"] != "whole-fruit tomato control":
            row["verified_image_availability"] = "Outside WT image analysis"
        elif row["study"] == "HUA22":
            row["verified_image_availability"] = "Unverified: source/figure retrieval blocked"
        elif row["study"] == "VEL20":
            row["verified_image_availability"] = "No suitable photographs in inspected article"
        elif row["study"] == "MIT23" and row["day"] == 0:
            row["verified_image_availability"] = "No photographed day zero"
        else:
            row["verified_image_availability"] = "Photograph rejected or awaiting current mask review"
        enriched.append(row)
    write_json(OUT / "per_image_measurements.json", dict(images=measured))
    save_contact_sheets(measured)
    write_json(OUT / "image_rejections.json", dict(images=rejected))
    write_csv(OUT / "per_image_measurements.csv", measured)
    write_json(OUT / "enriched_observations.json", dict(hue_scale="OpenCV uint8 HSV H: [0,180); fractional circular means permitted", observations=enriched))
    write_csv(OUT / "enriched_observations.csv", enriched)
    save_summary_plots(enriched)
    write_json(OUT / "execution.json", dict(python=os.sys.executable,
               executed_at_utc=datetime.now(timezone.utc).isoformat(),
               python_version=os.sys.version, opencv=cv2.__version__, numpy=np.__version__,
               crop_count=len(measured), paired_observations=len(groups),
               attempted_crop_count=len(crops), excluded_crop_count=len(rejected),
               repeated_measurements_identical=True,
               reviewed_crop_count=sum(r["masks_reviewed"] for r in measured),
               detector_hashes={k:digest(ROOT/'image_detection'/p) for k,p in DETECTORS.items()},
               manifest_sha256=digest(MANIFEST), inventory_sha256=digest(INVENTORY),
               recipe_sha256=digest(__file__), review_ledger_sha256=digest(review_path)))
    print(f"Saved {len(measured)} image measurements; {len(groups)} group/day observations; {len(enriched)} original rows preserved.")


if __name__ == "__main__":
    main()
