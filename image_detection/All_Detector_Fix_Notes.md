# Image detection: complete code-fix notes

Updated 27 October 2026. This file consolidates the detailed notes for all three detectors. Each section retains its code locations, excerpts, priorities, implementation guidance and acceptance tests. Line numbers refer to the specified notebook code cell.

## Contents

1. [Original detector](#original-detector-detailed-implementation-and-validation-notes)
2. [Traditional detector](#traditional-detector-detailed-implementation-and-validation-notes)
3. [Pretrained AI detector](#pretrained-ai-detector-detailed-implementation-and-validation-notes)

## Original detector: detailed implementation and validation notes

Updated 27 October 2026. Target: [Image_Detection_Final.ipynb](Image_Detection_Final.ipynb).

**Scope:** these are instructions for a future code change. This refinement changes documentation only. The three detector notebooks remain unchanged; the protected original must remain recoverable. Existing repairs in `scripts/process_wt_images.py` do not imply the standalone notebook has those repairs.

**Code coordinates:** “cell 2” means the second notebook cell, JSON index 1, which is the main Python code cell. Line numbers are relative to that cell, not to the notebook's JSON file. Locate by the quoted expression/function as well as the line number. After edits, regenerate these coordinates. Baseline SHA-256: `54ad1b66c65657b065bb68bebea3310bac341ef4606c7da1cc278d589ca842e9`.

**Evidence:** the historical raw-crop run and the later reviewed extraction are different workflows. The current reviewed result is 90 retained crops, 49 exclusions and 57 group/day photographic hues from 139 candidates. These are not 90 independent ethylene measurements or a segmentation-accuracy score. The [27 October audit](../results/image_detection/wt_research/contour_audit_20261027/AUDIT.md) and [gallery](../results/image_detection/wt_research/mask_review.html) contain the visual evidence. Human/assistant review of soft visible edges is not independent pixel-perfect ground truth.

**Priority:** P0 blocks use as an automatically trusted measurement; P1 improves and validates segmentation; P2 improves reproducibility. Optimize correct fruit identity and uncontaminated skin sampling first, then usable coverage. A method that rejects everything is not a successful detector. Report error and abstention together. No current evidence establishes universally optimal thresholds.

### Code map and recommended patch order

| Priority | Exact target in code cell 2 | Required outcome |
| --- | --- | --- |
| P0 | `measure_hue`, lines 78–86: blurred HSV proposal and center/area selection | A color proposal cannot certify the outer body or select the wrong instance. |
| P0 | Lines 87–104: geometry, square and skin pixels | Reject incomplete/ambiguous bodies before square placement; separate skin exclusions. |
| P0 | Lines 110–113: minimum pixels and mean | Add coverage and mixture checks; retain raw-H/degree distinction. |
| P1 | `measure_hue`, lines 70–118 and its callers | Recompute perturbations, expose diagnostics, invalidate stale review. |
| P1 | Lines 164–188: tuning/evaluation | Do not use hue agreement as proof of boundary correctness. |
| P2 | Lines 123–158 and saved metadata | Preserve source grouping and record rejection/measurement provenance. |

#### O1 — P0: replace silent center/area fallback with explicit instance selection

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

#### O2 — P0: separate body geometry and crop completeness from skin thresholds

**Location:** lines78–104; `GaussianBlur(...,(7,7),...)`, `rough_mask`, contour filling and `fruit_pixels`.

**Root cause:** saturation/brightness are used first to determine the outer shape and later to filter color. A white highlight touching the perimeter can remove real geometry, while colored background can extend it. Filling the selected external contour only fills internal holes; it cannot restore an incorrectly cut silhouette. A fixed7x7 blur can also move small-crop edges, which must be evaluated rather than assumed improved.

**Implementation:** create a distinct body-estimation step, preserving the source crop and an explicit complete/incomplete/uncertain assessment. A pure threshold method may remain suitable for a verified simple background; do not apply it indiscriminately. Check source completeness and the unmodified candidate before any eroding, clipping or forced-background operation. Preserve the actual crop-edge-contact flag. If the source has the missing pixels, enlarge and re-record the crop with its new hash; otherwise reject. Add `excluded_skin_mask` after geometry and keep it from moving the square.

**Known review cases:** cherry group/day IDs `ECLN-869534b10e9d` (day3), `ECLN-ed10b1a88dfc` (day5), `ECLN-2833d700f24c` (day7), and the second view of `ECLN-ef24fc557ab4` (Salas day9). These are published crops, not a blanket diagnosis of all external originals. Their hue stays blank unless a changed source crop/mask receives a new defensible review.

**Acceptance tests:** synthetic known circle with a white highlight at its edge retains the geometric circle; adding a calyx exclusion changes only sampled pixels; a crop that cuts through a fruit cannot pass by eroding away the contact. Compare known native-resolution masks, not only the displayed overlay.

#### O3 — P0: strengthen sampling acceptance without changing hue units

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

#### O4 — P1: change the tuning objective and evaluation evidence

**Location:** `TRAIN_DAYS,CHECK_DAYS` at line30; parameter grid at line164; hue-error scoring at lines167–168; held-out reporting at lines179–188.

The existing split-by-original-day before augmentation is a safeguard and must remain. Its limitation is sample size and label provenance. First reject invalid masks using independent visible-boundary evidence; only then compare square/quality settings. Use an untouched source-grouped image set for final segmentation evaluation. Report mask errors and hue errors separately. Do not choose a silhouette because it reproduces65.38 or another reference hue. Preserve the five protected degree-valued references and the mechanistic model's measured arrays.

#### Suggested implementation sequence

First introduce source/target checks and failure diagnostics while preserving the old baseline. Next separate geometry and exclusions. Then add sampling and perturbation gates. Finally reevaluate segmentation and, only if justified, sampling settings. Keep the original notebook recoverable; do not overwrite it as part of an unreviewed refactor. Promote the successor only after the evidence below is complete.

### Shared measurement contract: preserve this while changing segmentation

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

### Evidence required before adopting the change

1. Freeze source/crop IDs, hashes, original masks, outputs and rejection reasons. Keep all 139 candidates in the evaluation inventory, including previously rejected examples. The current 90/49 split is a baseline, not a quota to reproduce.
2. Obtain separate visible-boundary annotations for an evaluation subset. Mark occluded/blurred regions as uncertain rather than inventing ground truth. Separate source publications/figures, fruit views and augmented copies across development and evaluation. Use source-grouped evaluation; the five original cherry images alone cannot establish broad generalization.
3. Report target-selection mistakes, accepted invalid crops, accepted coverage, visible-region overlap/boundary error, and circular hue sensitivity. Report by source, color stage, background, size, glare and occlusion. A correct interior patch with a wrong body outline must not be counted as correct full-body segmentation.
4. Run one change at a time against the frozen baseline. Hard regression cases must no longer produce accepted wrong-target or demonstrably clipped masks. Review new abstentions as well as apparent gains. Do not select settings by maximizing accepted count, conservative-guide IoU or agreement with expected ripening hues alone.
5. Recheck source/group/day/cultivar/treatment joins and all 536 observation IDs. Photographs/views are not extra independent ethylene labels. Changed masks/settings invalidate previous review signatures; approval must be explicitly renewed after inspection. Keep original model reference arrays and source workbooks intact.

The existing 19 tests in `tests/test_wt_image_integration.py` cover the reviewed wrapper and data preservation. Reuse relevant fixtures and add standalone-notebook regression tests; those 19 passes do not certify a newly changed notebook. Load function definitions without running notebook augmentation or model-fitting cells. Avoid rerunning the expensive mechanistic evaluation for detector documentation or isolated segmentation work.

### Primary references

- [OpenCV HSV conversion conventions](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html).
- [Grouped cross-validation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html).

---

## Traditional detector: detailed implementation and validation notes

Updated 27 October 2026. Target: [Image_Detection_Traditional_Improved.ipynb](Image_Detection_Traditional_Improved.ipynb).

**Scope:** these are instructions for a future code change. This refinement changes documentation only. The three detector notebooks remain unchanged; the protected original must remain recoverable. Existing repairs in `scripts/process_wt_images.py` do not imply the standalone notebook has those repairs.

**Code coordinates:** “cell 2” means the second notebook cell, JSON index 1, which is the main Python code cell. Line numbers are relative to that cell, not to the notebook's JSON file. Locate by the quoted expression/function as well as the line number. After edits, regenerate these coordinates. Baseline SHA-256: `68ced3f9079784761963ef61d61d40fc36e064ba5a398a0c66de106b3c3b71f9`.

**Evidence:** the historical raw-crop run and the later reviewed extraction are different workflows. The current reviewed result is 90 retained crops, 49 exclusions and 57 group/day photographic hues from 139 candidates. These are not 90 independent ethylene measurements or a segmentation-accuracy score. The [27 October audit](../results/image_detection/wt_research/contour_audit_20261027/AUDIT.md) and [gallery](../results/image_detection/wt_research/mask_review.html) contain the visual evidence. Human/assistant review of soft visible edges is not independent pixel-perfect ground truth.

**Priority:** P0 blocks use as an automatically trusted measurement; P1 improves and validates segmentation; P2 improves reproducibility. Optimize correct fruit identity and uncontaminated skin sampling first, then usable coverage. A method that rejects everything is not a successful detector. Report error and abstention together. No current evidence establishes universally optimal thresholds.

### Code map and recommended patch order

| Priority | Exact target in code cell 2 | Required outcome |
| --- | --- | --- |
| P0 | `select_component`, lines55–68 | Detect incomplete sources and require one intended instance. |
| P0 | `segment_tomato`, lines177–198 and230–231 | Border pixels must not automatically define background when fruit reaches them. |
| P0 | Lines205–220: proposal deduplication/ranking | Resolve instance identity across proposals before selecting geometry. |
| P1 | Lines222–235: GrabCut initialization | Avoid locking an interior patch or missing shoulder into the labels. |
| P1 | Lines236–243: final boundary check/upscaling | Check complete extent and native-resolution output, not merely a nearby edge. |
| P1 | `measure_hue`, lines71–129 | Preserve existing gates; add exclusions, perturbations and review binding. |

The historical raw-crop run returned118 values and rejected21 of139. Those118 outputs are not118 verified full-body boundaries.

#### T1 — P0: preserve source truncation evidence before background labeling

Code cell 2, lines 55–58:

```python
        touches = sum([x == 0, y == 0, x + w == width, y + h == height])
        if touches >= 3:
            continue
        if target_point is not None and cv2.pointPolygonTest(contour, target_point, False) < 0:
```
Code cell 2, lines 226–231:

```python
    labels[y1:y2, x1:x2] = cv2.GC_PR_BGD
    labels[candidate > 0] = cv2.GC_PR_FGD
    interior = cv2.distanceTransform(candidate, cv2.DIST_L2, 5)
    labels[interior > .45 * interior.max()] = cv2.GC_FGD
    labels[[0, -1], :] = cv2.GC_BGD
    labels[:, [0, -1]] = cv2.GC_BGD
```
**Confirmed weakness:** a component touching one or two frame sides can survive selection, yet later code forces every border pixel to definite background. The final mask may therefore appear safely inside the frame after real fruit was removed. An output-only edge test cannot detect every such case.

**Change:** establish crop completeness on the original source/proposals before forced background labels. Carry that status through refinement and upscaling. Use only independently defensible background seeds; never label a known target/guide pixel definite background because it is on the border. Reject a genuinely cut source or recrop from original pixels when available. If completeness cannot be determined automatically, return a review decision instead of a trusted hue. Do not change the condition to `touches>=1` and call the problem solved: that is a useful conservative output gate, not a substitute for source assessment.

**Tests:** complete fruit with a small background margin remains measurable; a fruit crossing one frame edge is not accepted after GrabCut trims the outer row; a tight but complete crop is distinguished from missing source pixels through reviewed evidence. Check pre-label and post-label masks in the failure record.

#### T2 — P0: compare biological instance identity across all proposals

**Locations:** `select_component` lines40–69 and `segment_tomato` lines205–220. The within-proposal score combines area/solidity/circularity; final proposal selection uses another shape score.

Code cell 2, lines 213–220:

```python
            duplicate = any(np.count_nonzero((candidate > 0) & (old[1] > 0)) / max(np.count_nonzero((candidate > 0) | (old[1] > 0)), 1) > .75 for old in candidates)
            if not duplicate:
                candidates.append((score, candidate, contour))
        except ValueError:
            continue
    if not candidates:
        raise ValueError("No reliable foreground proposal. Use a clearer background or set target_point.")
    _, candidate, contour = max(candidates, key=lambda item: item[0])
```
**Root cause:** ambiguity is checked within each proposal, but different proposals can pick different fruit. The maximum score across these candidates still wins. The IoU-based duplicate suppression only removes similar masks; it does not establish that the surviving masks refer to one intended fruit. More circular is not necessarily more correct, especially for elongated or lobed cultivars.

**Change:** attach candidate provenance and target/guide membership to each proposal. Group candidates by the intended instance before ranking their geometry. If proposals disagree about instance identity or one represents only a bright patch, abstain or require a reviewed seed. After GrabCut, verify the same target/seeded interior is retained. Preserve the existing optional target validation and reject invalid coordinates. Do not replace this with a stronger universal circularity cutoff.

**Tests:** arrange two round fruit of different sizes and swap which is targeted; reverse proposal order and confirm the same instance/result; add an elongated single fruit and a round highlight so the patch cannot win solely by shape. A touching-fruit blob must not pass as one confidently identified fruit without validated separation.

#### T3 — P1: repair initialization that can lock in an interior patch

Code cell 2, lines 222–229:

```python
    x, y, w, h = cv2.boundingRect(contour)
    margin = max(3, round(.12 * max(w, h)))
    x1, y1, x2, y2 = max(0, x - margin), max(0, y - margin), min(work.shape[1], x + w + margin), min(work.shape[0], y + h + margin)
    labels = np.full(work.shape[:2], cv2.GC_BGD, np.uint8)
    labels[y1:y2, x1:x2] = cv2.GC_PR_BGD
    labels[candidate > 0] = cv2.GC_PR_FGD
    interior = cv2.distanceTransform(candidate, cv2.DIST_L2, 5)
    labels[interior > .45 * interior.max()] = cv2.GC_FGD
```
**Mechanism to test:** the candidate controls both its allowed neighborhood and definite foreground seeds. If it is a highlight or excludes the dark shoulder, this initialization can reinforce the error. The reviewed wrapper's separate narrow-band trial cut diagonally across cherry fruit and was rejected. This is an observed warning about that trial, not proof that this notebook's12% margin always fails.

**Change:** log the proposal, allowed region and definite/probable seeds. Only use a definite seed after validating its membership in the intended fruit; verify that trusted foreground/background sets do not overlap. When supported by the full source, compare a small, predefined set of allowed-region expansions or reviewed foreground/background strokes. Keep expansion constrained to the intended instance; expanding blindly can absorb a neighbor. Reject if no unambiguous background/foreground seed set exists. Do not run arbitrary expansion loops until the expected hue appears.

**Tests:** a tomato with a bright center and dark shoulder must recover the visible body or abstain, never silently accept just the center; adding a neighboring fruit must not cause expansion to switch objects; empty/contradictory seeds must fail with a clear reason. Compare allowed-region masks as well as final contours.

#### T4 — P1: replace weak evidence of local edges with full-object validation

Code cell 2, lines 236–243:

```python
    # A bright patch inside camouflaged fruit is not enough evidence for the full fruit boundary.
    boundary = cv2.morphologyEx(selected, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    supported = cv2.dilate(raw_edges, np.ones((5, 5), np.uint8)) > 0
    if not boundary.any() or supported[boundary].mean() < .1:
        raise ValueError("Foreground boundary is too weak to distinguish the fruit from its background reliably.")
    if scale < 1:
        selected = cv2.resize(selected, (width, height), interpolation=cv2.INTER_NEAREST)
    return selected
```
**What is present:** edge support is already checked. **What it cannot establish:** a bright patch inside the fruit can itself have a Canny boundary. Passing the0.1 check is not proof of a complete body.

**Change:** treat edge support as one diagnostic alongside source completeness, intended-target retention, proposal agreement and comparison to independent visible-boundary annotations. Inspect boundaries at native resolution after nearest-neighbor upscaling as well as at working resolution. Do not simply increase0.1 until the visible problem disappears. Any revised cutoff needs development/held-out evidence. Preserve uncertain/occluded regions instead of forcing them into an accurate-area claim.

**Tests:** include the known Mitalo partial-patch failures and pale green fruit against similar backgrounds. An interior patch can have strong edges yet must not count as correct whole-object geometry. Add a low-resolution example so the test reveals whether resizing/morphology is moving the sampling square.

#### T5 — P1: keep good measurement safeguards; add the missing separation/review layers

**Location:** `measure_hue` lines89–129. The notebook already samples untouched pixels, erodes the interior, checks30 pixels and15% square coverage, screens resultant length below0.35, retains percentile ties and reports exposure. Preserve these checks; do not duplicate them with different hidden constants.

Add an optional skin-exclusion mask only after square placement. Add full remeasurement for both boundary perturbations and explicit source/crop/settings/mask hashes. Existing exposure warnings must not become automatic accuracy claims or a silent brightness correction. Use native-resolution RGB for every hue comparison.

**Tests:** calyx exclusion leaves contour area and ROI unchanged; both perturbed masks remain measurable or the observation stays unapproved; changing the source/target/mask invalidates review. Keep degrees and raw H separate, including in threshold/sensitivity reporting.

#### Suggested implementation sequence

Fix source/background assumptions and target identity first, then evaluate GrabCut initialization and native-resolution boundaries. Add shared measurement/review safeguards without redesigning the square. Reuse the current tests but evaluate this standalone detector separately. Preserve its Lab palette, chroma and edge alternatives as candidate generators until comparative evidence supports removal; these are useful mechanisms, not themselves confirmed bugs.

### Shared measurement contract: preserve this while changing segmentation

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

### Evidence required before adopting the change

1. Freeze source/crop IDs, hashes, original masks, outputs and rejection reasons. Keep all 139 candidates in the evaluation inventory, including previously rejected examples. The current 90/49 split is a baseline, not a quota to reproduce.
2. Obtain separate visible-boundary annotations for an evaluation subset. Mark occluded/blurred regions as uncertain rather than inventing ground truth. Separate source publications/figures, fruit views and augmented copies across development and evaluation. Use source-grouped evaluation; the five original cherry images alone cannot establish broad generalization.
3. Report target-selection mistakes, accepted invalid crops, accepted coverage, visible-region overlap/boundary error, and circular hue sensitivity. Report by source, color stage, background, size, glare and occlusion. A correct interior patch with a wrong body outline must not be counted as correct full-body segmentation.
4. Run one change at a time against the frozen baseline. Hard regression cases must no longer produce accepted wrong-target or demonstrably clipped masks. Review new abstentions as well as apparent gains. Do not select settings by maximizing accepted count, conservative-guide IoU or agreement with expected ripening hues alone.
5. Recheck source/group/day/cultivar/treatment joins and all 536 observation IDs. Photographs/views are not extra independent ethylene labels. Changed masks/settings invalidate previous review signatures; approval must be explicitly renewed after inspection. Keep original model reference arrays and source workbooks intact.

The existing 19 tests in `tests/test_wt_image_integration.py` cover the reviewed wrapper and data preservation. Reuse relevant fixtures and add standalone-notebook regression tests; those 19 passes do not certify a newly changed notebook. Load function definitions without running notebook augmentation or model-fitting cells. Avoid rerunning the expensive mechanistic evaluation for detector documentation or isolated segmentation work.

### Primary references

- [OpenCV GrabCut initialization and foreground/background correction](https://docs.opencv.org/4.x/d8/d83/tutorial_py_grabcut.html): hard labels constrain refinement, so incorrect seeds need correction rather than additional iterations alone.
- [OpenCV HSV conventions](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html).

---

## Pretrained AI detector: detailed implementation and validation notes

Updated 27 October 2026. Target: [Image_Detection_AI_Improved.ipynb](Image_Detection_AI_Improved.ipynb).

**Scope:** these are instructions for a future code change. This refinement changes documentation only. The three detector notebooks remain unchanged; the protected original must remain recoverable. Existing repairs in `scripts/process_wt_images.py` do not imply the standalone notebook has those repairs.

**Code coordinates:** “cell 2” means the second notebook cell, JSON index 1, which is the main Python code cell. Line numbers are relative to that cell, not to the notebook's JSON file. Locate by the quoted expression/function as well as the line number. After edits, regenerate these coordinates. Baseline SHA-256: `c5fb202bdd4a4e720ce0f91c7ef6cdf2e6147576aed339e4719464243dac066f`.

**Evidence:** the historical raw-crop run and the later reviewed extraction are different workflows. The current reviewed result is 90 retained crops, 49 exclusions and 57 group/day photographic hues from 139 candidates. These are not 90 independent ethylene measurements or a segmentation-accuracy score. The [27 October audit](../results/image_detection/wt_research/contour_audit_20261027/AUDIT.md) and [gallery](../results/image_detection/wt_research/mask_review.html) contain the visual evidence. Human/assistant review of soft visible edges is not independent pixel-perfect ground truth.

**Priority:** P0 blocks use as an automatically trusted measurement; P1 improves and validates segmentation; P2 improves reproducibility. Optimize correct fruit identity and uncontaminated skin sampling first, then usable coverage. A method that rejects everything is not a successful detector. Report error and abstention together. No current evidence establishes universally optimal thresholds.

### Code map and recommended patch order

| Priority | Exact target in code cell 2 | Required outcome |
| --- | --- | --- |
| P0 | `select_component`, lines41–70 | A salient region must be tied to one intended fruit, with source completeness checked. |
| P0 | `segment_tomato`, lines202–211 | Keep relative saliency separate from calibrated confidence and measurement acceptance. |
| P1 | Lines196–210: resize, normalization and morphology | Quantify boundary sensitivity and verify parity with the cached model's reference. |
| P1 | `measure_hue`, lines72–130 | Add skin exclusions, full perturbation checks and persistent review binding. |
| P2 | `MODEL_PATH` and `get_network`, lines175–189 | Make execution portable without weakening weight provenance. |
| P2 | Future fine-tuning/evaluation | Require independent segmentation labels and source-grouped testing first. |

Historical raw-crop inference returned133 values and rejected6 of139. U2NETP is a pretrained foreground-saliency model here, not a tomato-instance model trained or independently validated on this dataset. The later reviewed90 masks must not be attributed to automatic U2NETP accuracy.

#### A1 — P0: distinguish salient foreground from the intended fruit instance

**Locations:** `select_component` lines41–70; final call at line211.

**Confirmed behavior:** component ranking uses area/shape, permits contact with one or two crop edges and selects the top candidate when the score gap is large enough. A score gap does not establish fruit identity. The model can include calyx, joined fruit or another prominent object as foreground.

**Change:** retain the validated `target_point` option and add a reviewed guide/instance association when needed. Select by intended-instance agreement before geometric plausibility. If multiple connected fruit remain inseparable, abstain instead of calling the whole blob one fruit. Check source completeness before inference and candidate contact before erosion. A clipped input cannot become complete merely because the output mask shrinks inward. Do not assume a target point alone proves the selected mask's full extent.

**Tests:** a small targeted fruit beside a larger salient object stays the target; a highlighted calyx is not silently selected as the body; one-edge truncation is rejected or explicitly requires review; joined fruit cannot pass without defensible instance separation. Use the published cherry and Salas crop cases for regression, without assuming their exact output is identical under every detector.

#### A2 — P0: preserve saliency diagnostics and avoid false confidence

Code cell 2, lines 202–211:

```python
    prediction = network.forward(network.getUnconnectedOutLayersNames())[0][0, 0]
    low, high = float(prediction.min()), float(prediction.max())
    if not np.isfinite(prediction).all() or high - low < 1e-4 or high < .1:
        raise ValueError("The pretrained model did not identify a usable foreground region.")
    # This stretched saliency map is not a calibrated probability that a pixel is tomato.
    relative = (prediction - low) / (high - low)
    relative = cv2.resize(relative, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_LINEAR)
    binary = (relative >= .5).astype(np.uint8) * 255
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    selected, _ = select_component(binary, target_point)
```
**Confirmed code path:** each map is stretched using its own minimum and maximum, then thresholded at0.5. The notebook already comments that this is not calibrated probability. The remaining task is to carry that distinction into acceptance, saved output and evaluation.

**Change:** retain map minimum/maximum/range, the selected output identifier and threshold in diagnostics. A0.5 relative threshold must never be printed as50% probability of tomato membership. Preserve existing finite/range checks; do not weaken them merely to raise output coverage. Assess a small predefined threshold neighborhood on development images and record native mask/ROI/hue changes. If target or boundary changes materially, require review or abstain. The tolerance defining “material” must be chosen before final evaluation and reported; no universal value is established by the current audit.

**Tests:** an artificial low-contrast map that becomes visually crisp after stretching must not acquire an invented confidence score; threshold changes that switch selected instances must trigger ambiguity; NaNs, an effectively flat map and missing foreground retain clear failure paths. Synthetic-map tests validate control flow, not real-image accuracy.

#### A3 — P1: verify preprocessing/output parity before changing model behavior

**Location:** lines196–202: RGB/Lanczos320x320 resize, per-image maximum scaling, channel normalization, tensor layout and first-output selection. Lines208–210 resize the relative map to original size and close it morphologically.

**Required experiment:** freeze cached weights/checksum and compare the intended output against its reference implementation on a fixed set of source images. Confirm BGR→RGB order, shape, normalization, interpolation and output-head identity. Assert a finite two-dimensional map of the expected size before postprocessing. The present first-output index is an explicit behavior to verify, not a demonstrated wrong output. Do not switch it without parity evidence.

**Potential limitations to quantify:** square resizing can distort aspect ratio; closing can join narrow gaps or absorb thin calyx; resizing back can move small-crop boundaries. These are testable risks, not proof that letterboxing or a different model will improve results. Compare the existing resize with a padding alternative only as a separately evaluated experiment; if padding is used, reverse it exactly before native-resolution sampling. Never measure hue on the320x320 network input or manufacture resolution by upscaling a tiny published crop.

**Tests:** wide/elongated fruit, tiny fruit, adjacent fruit separated by a narrow gap, and glare at the body edge; log masks before/after resizing and morphology. Check whether native contours, centroid and ROI change, not just whether the model returns a map.

#### A4 — P1: separate saliency geometry, skin exclusions and approval

**Location:** `measure_hue` lines89–130. Existing original-pixel sampling, interior erosion,30-pixel/15% coverage gates, circular resultant screening, percentile ties and exposure diagnostics should remain.

Add a distinct calyx/scar exclusion mask after geometric square placement. Foreground saliency including a calyx is not necessarily a model error, but using that calyx for skin hue is a measurement error. If it changes body geometry or square placement, review the body annotation separately. Add full remeasurement under erosion/dilation and bind final acceptance to source/crop, model hash, preprocessing, target, thresholds and actual body/valid-pixel hashes. An altered threshold or model must invalidate previous review.

**Tests:** adding the same skin exclusion leaves body/ROI unchanged; both perturbations must be measurable; changed weights, target or actual masks cannot inherit approval; the output still distinguishes raw OpenCV H and degree-valued hue. Exposure diagnostics do not correct unknown publication lighting.

#### A5 — P2: remove machine-specific paths and preserve model identity

Code cell 2, lines 175–178:

```python
MODEL_PATH = Path(r"D:\Connor's_Drive\Codex_Editing\data\models\u2netp\u2netp.onnx")
MODEL_SHA256 = "309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8"
_NETWORK = None

```
**Change:** resolve the default weight path from an explicit project root or user-supplied path, keeping the verified SHA-256 requirement and offline missing-file error. Pass or cache model identity with the loaded network so changing a path/checksum cannot silently reuse a previously cached network. Preserve CPU/backend settings in the run record. Test successful loading, a missing file, wrong checksum and explicitly changed model identity. Portability work must not introduce an automatic network download or alter global settings.

#### A6 — P2: choose adaptation only after measuring the failure

Before fine-tuning, build an independent visible-mask benchmark, mark ambiguous regions, and split by publication/source. Establish whether errors come from instance identity, clipping, label quality or the saliency model. Fine-tuning cannot recover pixels missing from a source figure.90 retained photos support57 group/day hue rows, not90 independent emission labels; augmented copies do not add independent source conditions. A hue regressor trained on this detector's own derived hues would learn its behavior and bias, not independently validate ethylene biology.

Promote a new model only if the held-out error/coverage tradeoff improves against both the frozen saliency baseline and the traditional method. Freeze all development choices before the final comparison, report source-specific failures and preserve old weights and outputs.

### Shared measurement contract: preserve this while changing segmentation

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

### Evidence required before adopting the change

1. Freeze source/crop IDs, hashes, original masks, outputs and rejection reasons. Keep all 139 candidates in the evaluation inventory, including previously rejected examples. The current 90/49 split is a baseline, not a quota to reproduce.
2. Obtain separate visible-boundary annotations for an evaluation subset. Mark occluded/blurred regions as uncertain rather than inventing ground truth. Separate source publications/figures, fruit views and augmented copies across development and evaluation. Use source-grouped evaluation; the five original cherry images alone cannot establish broad generalization.
3. Report target-selection mistakes, accepted invalid crops, accepted coverage, visible-region overlap/boundary error, and circular hue sensitivity. Report by source, color stage, background, size, glare and occlusion. A correct interior patch with a wrong body outline must not be counted as correct full-body segmentation.
4. Run one change at a time against the frozen baseline. Hard regression cases must no longer produce accepted wrong-target or demonstrably clipped masks. Review new abstentions as well as apparent gains. Do not select settings by maximizing accepted count, conservative-guide IoU or agreement with expected ripening hues alone.
5. Recheck source/group/day/cultivar/treatment joins and all 536 observation IDs. Photographs/views are not extra independent ethylene labels. Changed masks/settings invalidate previous review signatures; approval must be explicitly renewed after inspection. Keep original model reference arrays and source workbooks intact.

The existing 19 tests in `tests/test_wt_image_integration.py` cover the reviewed wrapper and data preservation. Reuse relevant fixtures and add standalone-notebook regression tests; those 19 passes do not certify a newly changed notebook. Load function definitions without running notebook augmentation or model-fitting cells. Avoid rerunning the expensive mechanistic evaluation for detector documentation or isolated segmentation work.

### Primary references

- [rembg U2NETP session source](https://github.com/danielgatis/rembg/blob/main/rembg/sessions/u2netp.py): reference the implementation/version compatible with the cached export; the current upstream page alone does not prove parity with an older ONNX file.
- [OpenCV HSV conventions](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html).
- [Grouped cross-validation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html).
