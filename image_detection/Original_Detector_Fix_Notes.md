# Original detector: detailed implementation and validation notes

Updated 27 October 2026. Target: [Image_Detection_Final.ipynb](Image_Detection_Final.ipynb).

**Scope:** these are instructions for a future code change. This refinement changes documentation only. The three detector notebooks remain unchanged; the protected original must remain recoverable. Existing repairs in `scripts/process_wt_images.py` do not imply the standalone notebook has those repairs.

**Code coordinates:** “cell 2” means the second notebook cell, JSON index 1, which is the main Python code cell. Line numbers are relative to that cell, not to the notebook's JSON file. Locate by the quoted expression/function as well as the line number. After edits, regenerate these coordinates. Baseline SHA-256: `54ad1b66c65657b065bb68bebea3310bac341ef4606c7da1cc278d589ca842e9`.

**Evidence:** the historical raw-crop run and the later reviewed extraction are different workflows. The current reviewed result is 90 retained crops, 49 exclusions and 57 group/day photographic hues from 139 candidates. These are not 90 independent ethylene measurements or a segmentation-accuracy score. The [27 October audit](../results/image_detection/wt_research/contour_audit_20261027/AUDIT.md) and [gallery](../results/image_detection/wt_research/mask_review.html) contain the visual evidence. Human/assistant review of soft visible edges is not independent pixel-perfect ground truth.

**Priority:** P0 blocks use as an automatically trusted measurement; P1 improves and validates segmentation; P2 improves reproducibility. Optimize correct fruit identity and uncontaminated skin sampling first, then usable coverage. A method that rejects everything is not a successful detector. Report error and abstention together. No current evidence establishes universally optimal thresholds.

## Code map and recommended patch order

| Priority | Exact target in code cell 2 | Required outcome |
| --- | --- | --- |
| P0 | `measure_hue`, lines 78–86: blurred HSV proposal and center/area selection | A color proposal cannot certify the outer body or select the wrong instance. |
| P0 | Lines 87–104: geometry, square and skin pixels | Reject incomplete/ambiguous bodies before square placement; separate skin exclusions. |
| P0 | Lines 110–113: minimum pixels and mean | Add coverage and mixture checks; retain raw-H/degree distinction. |
| P1 | `measure_hue`, lines 70–118 and its callers | Recompute perturbations, expose diagnostics, invalidate stale review. |
| P1 | Lines 164–188: tuning/evaluation | Do not use hue agreement as proof of boundary correctness. |
| P2 | Lines 123–158 and saved metadata | Preserve source grouping and record rejection/measurement provenance. |

### O1 — P0: replace silent center/area fallback with explicit instance selection

Code cell 2, lines 78–86:

```python
    height, width = image.shape[:2]
    blurred = cv2.GaussianBlur(image, (7, 7), 0)
    hsv_blurred = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
    rough_mask = ((hsv_blurred[:, :, 1] > 40) & (hsv_blurred[:, :, 2] > 40)).astype(np.uint8)*255
    contours, _ = cv2.findContours(rough_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError("No coloured fruit region found; do not report this as zero hue.")
    central = [c for c in contours if cv2.pointPolygonTest(c, (width//2, height//2), False) >= 0]
    fruit = max(central or contours, key=cv2.contourArea)
```
**What is confirmed:** the center-containing contour is preferred, and the largest contour is selected if no contour contains the center. Neither rule establishes which fruit was intended. A joined contour can contain the center and multiple fruit. Historical output on all139 candidates is therefore not an acceptance result.

**Change:** add an optional validated `target_point` or reviewed guide/instance input. Use the HSV mask as one proposal, not as proof of the boundary. A target must lie in exactly one acceptable instance; zero/multiple matches must raise an explicit rejection. Require target/guide agreement after refinement too. A guide must not be substituted directly as a supposedly detected ellipse. On a legacy call with no target, proceed only when a single defensible instance remains; otherwise request review. Keep touching fruit rejected until an independently validated instance separation exists.

**Do not copy a new largest-component fallback into the replacement.** The wrapper's repaired overlap selection addresses a related failure, but a broad guide can itself overlap two fruit. Add an ambiguity check rather than assuming maximum overlap is sufficient in every scene.

**Acceptance tests:** put a small intended fruit beside a larger distractor, including a distractor at image center; the supplied target must retain the small fruit. Put two touching fruit in one connected blob; the measurement must abstain unless separation is independently supported. Add an off-center, single-fruit image so the fix does not rely on centering.

### O2 — P0: separate body geometry and crop completeness from skin thresholds

**Location:** lines78–104; `GaussianBlur(...,(7,7),...)`, `rough_mask`, contour filling and `fruit_pixels`.

**Root cause:** saturation/brightness are used first to determine the outer shape and later to filter color. A white highlight touching the perimeter can remove real geometry, while colored background can extend it. Filling the selected external contour only fills internal holes; it cannot restore an incorrectly cut silhouette. A fixed7x7 blur can also move small-crop edges, which must be evaluated rather than assumed improved.

**Implementation:** create a distinct body-estimation step, preserving the source crop and an explicit complete/incomplete/uncertain assessment. A pure threshold method may remain suitable for a verified simple background; do not apply it indiscriminately. Check source completeness and the unmodified candidate before any eroding, clipping or forced-background operation. Preserve the actual crop-edge-contact flag. If the source has the missing pixels, enlarge and re-record the crop with its new hash; otherwise reject. Add `excluded_skin_mask` after geometry and keep it from moving the square.

**Known review cases:** cherry group/day IDs `ECLN-869534b10e9d` (day3), `ECLN-ed10b1a88dfc` (day5), `ECLN-2833d700f24c` (day7), and the second view of `ECLN-ef24fc557ab4` (Salas day9). These are published crops, not a blanket diagnosis of all external originals. Their hue stays blank unless a changed source crop/mask receives a new defensible review.

**Acceptance tests:** synthetic known circle with a white highlight at its edge retains the geometric circle; adding a calyx exclusion changes only sampled pixels; a crop that cuts through a fruit cannot pass by eroding away the contact. Compare known native-resolution masks, not only the displayed overlay.

### O3 — P0: strengthen sampling acceptance without changing hue units

Code cell 2, lines 107–116:

```python
    roi = np.zeros_like(valid)
    roi[y1:y2, x1:x2] = True
    valid &= roi
    if valid.sum() < 30:
        raise ValueError("Too few valid pixels for a colour measurement.")
    hue_opencv = circular_hue_mean(hue[valid])
    measurement = dict(hue=2*hue_opencv, hue_opencv=hue_opencv, valid_pixels=int(valid.sum()),
                       saturation=float(saturation[valid].mean()), value=float(value[valid].mean()),
                       roi=(x1, y1, x2, y2))
    if return_masks:
```
**Change:** compute `roi_area=(x2-x1)*(y2-y1)` after validating positive in-bounds ROI dimensions. Record `coverage=valid.sum()/roi_area`. Add a minimum coverage check alongside30 pixels. Compute circular resultant length `abs(mean(exp(1j * 2*pi*H/180)))` before reporting a single mean. The reviewed wrapper's coverage0.15 and resultant0.35 are starting screening settings, not validated scientific accuracy limits; preserve them as explicit named configuration, evaluate false acceptance/rejection and freeze settings before held-out testing. Add a separate warning range if useful; never silently replace a rejected hue with zero.

**Acceptance tests:** a large square with31 surviving pixels must not pass simply because31 exceeds30; circular H values179 and1 average near0, while opposing directions produce an undefined/ambiguous result; uniform brightness retains threshold ties. Return HSV degrees through the existing `hue` field and raw H through `hue_opencv` consistently.

### O4 — P1: change the tuning objective and evaluation evidence

**Location:** `TRAIN_DAYS,CHECK_DAYS` at line30; parameter grid at line164; hue-error scoring at lines167–168; held-out reporting at lines179–188.

The existing split-by-original-day before augmentation is a safeguard and must remain. Its limitation is sample size and label provenance. First reject invalid masks using independent visible-boundary evidence; only then compare square/quality settings. Use an untouched source-grouped image set for final segmentation evaluation. Report mask errors and hue errors separately. Do not choose a silhouette because it reproduces65.38 or another reference hue. Preserve the five protected degree-valued references and the mechanistic model's measured arrays.

### Suggested implementation sequence

First introduce source/target checks and failure diagnostics while preserving the old baseline. Next separate geometry and exclusions. Then add sampling and perturbation gates. Finally reevaluate segmentation and, only if justified, sampling settings. Keep the original notebook recoverable; do not overwrite it as part of an unreviewed refactor. Promote the successor only after the evidence below is complete.

## Shared measurement contract: preserve this while changing segmentation

Keep the existing success keys `hue_opencv`, `hue`, `valid_pixels` and `roi`, and preserve `return_masks=True` behavior. Introduce new inputs as optional keyword-only arguments so existing positional calls keep working. For invalid measurements, continue raising a descriptive `ValueError`; callers that write tables must translate rejection to a genuine blank, never zero. Diagnostic records may describe a failed candidate, but must not mark it reviewed or eligible for a numerical join.

The intended order is:

```text
validate original BGR image and source crop
→ identify one intended fruit and assess source completeness
→ obtain visible body geometry, with uncertainty where necessary
→ calculate centroid/area and the existing analysis square
→ apply separate skin exclusions and color-quality filters
→ measure original pixels and screen coverage/hue mixture
→ rerun the measurement for boundary perturbations
→ save masks, source identity, settings and review status
```

Use `body_mask` only for geometry. An `excluded_skin_mask` removes calyx/scar from color sampling without changing body area, centroid or square. Never use the expected ripeness/hue, ethylene value or sampling day to choose a silhouette. Hidden skin under a stem cannot be recovered by declaring a flat cap to be the true edge. Preserve an approximate/occluded flag or abstain from a complete-body claim.

Measure HSV from the unchanged input, not blurred, resized, white-balanced or overlaid pixels. Preserve `square_divisor=3.5`, `down_shift=0.10`, and `glare_pct=96` as comparison defaults until a separate experiment justifies changing them. Keep percentile ties. The erosion for interior color sampling must not overwrite the geometric body mask or disguise crop-edge contact.

The hue contract is raw OpenCV H in `[0,180)` and HSV degrees equal to `2*H`. Keep circular averaging. For two raw-H measurements use `abs((h1-h2+90) % 180-90)` for the difference; multiply that difference by two only when reporting degrees. Do not apply the degree-based `hue_error` directly to raw H. Neither representation is a conversion to instrumental CIELAB/ColorQuest hue.

For boundary sensitivity, erode and dilate the body by one pixel and rerun the *complete* measurement, including square placement. Both variants must remain measurable. Keep skin exclusions fixed in original image coordinates. Log the maximum circular hue change; it is not a biological confidence interval. Two successful variants establish measurability, not automatically acceptable stability. Choose and freeze any maximum-change threshold using development data, then report held-out behavior.

## Evidence required before adopting the change

1. Freeze source/crop IDs, hashes, original masks, outputs and rejection reasons. Keep all 139 candidates in the evaluation inventory, including previously rejected examples. The current 90/49 split is a baseline, not a quota to reproduce.
2. Obtain separate visible-boundary annotations for an evaluation subset. Mark occluded/blurred regions as uncertain rather than inventing ground truth. Separate source publications/figures, fruit views and augmented copies across development and evaluation. Use source-grouped evaluation; the five original cherry images alone cannot establish broad generalization.
3. Report target-selection mistakes, accepted invalid crops, accepted coverage, visible-region overlap/boundary error, and circular hue sensitivity. Report by source, color stage, background, size, glare and occlusion. A correct interior patch with a wrong body outline must not be counted as correct full-body segmentation.
4. Run one change at a time against the frozen baseline. Hard regression cases must no longer produce accepted wrong-target or demonstrably clipped masks. Review new abstentions as well as apparent gains. Do not select settings by maximizing accepted count, conservative-guide IoU or agreement with expected ripening hues alone.
5. Recheck source/group/day/cultivar/treatment joins and all 536 observation IDs. Photographs/views are not extra independent ethylene labels. Changed masks/settings invalidate previous review signatures; approval must be explicitly renewed after inspection. Keep original model reference arrays and source workbooks intact.

The existing 19 tests in `tests/test_wt_image_integration.py` cover the reviewed wrapper and data preservation. Reuse relevant fixtures and add standalone-notebook regression tests; those 19 passes do not certify a newly changed notebook. Load function definitions without running notebook augmentation or model-fitting cells. Avoid rerunning the expensive mechanistic evaluation for detector documentation or isolated segmentation work.

## Primary references

- [OpenCV HSV conversion conventions](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html).
- [Grouped cross-validation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html).
