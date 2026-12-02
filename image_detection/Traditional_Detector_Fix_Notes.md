# Traditional detector: detailed implementation and validation notes

Updated 27 October 2026. Target: [Image_Detection_Traditional_Improved.ipynb](Image_Detection_Traditional_Improved.ipynb).

**Scope:** these are instructions for a future code change. This refinement changes documentation only. The three detector notebooks remain unchanged; the protected original must remain recoverable. Existing repairs in `scripts/process_wt_images.py` do not imply the standalone notebook has those repairs.

**Code coordinates:** “cell 2” means the second notebook cell, JSON index 1, which is the main Python code cell. Line numbers are relative to that cell, not to the notebook's JSON file. Locate by the quoted expression/function as well as the line number. After edits, regenerate these coordinates. Baseline SHA-256: `68ced3f9079784761963ef61d61d40fc36e064ba5a398a0c66de106b3c3b71f9`.

**Evidence:** the historical raw-crop run and the later reviewed extraction are different workflows. The current reviewed result is 90 retained crops, 49 exclusions and 57 group/day photographic hues from 139 candidates. These are not 90 independent ethylene measurements or a segmentation-accuracy score. The [27 October audit](../results/image_detection/wt_research/contour_audit_20261027/AUDIT.md) and [gallery](../results/image_detection/wt_research/mask_review.html) contain the visual evidence. Human/assistant review of soft visible edges is not independent pixel-perfect ground truth.

**Priority:** P0 blocks use as an automatically trusted measurement; P1 improves and validates segmentation; P2 improves reproducibility. Optimize correct fruit identity and uncontaminated skin sampling first, then usable coverage. A method that rejects everything is not a successful detector. Report error and abstention together. No current evidence establishes universally optimal thresholds.

## Code map and recommended patch order

| Priority | Exact target in code cell 2 | Required outcome |
| --- | --- | --- |
| P0 | `select_component`, lines55–68 | Detect incomplete sources and require one intended instance. |
| P0 | `segment_tomato`, lines177–198 and230–231 | Border pixels must not automatically define background when fruit reaches them. |
| P0 | Lines205–220: proposal deduplication/ranking | Resolve instance identity across proposals before selecting geometry. |
| P1 | Lines222–235: GrabCut initialization | Avoid locking an interior patch or missing shoulder into the labels. |
| P1 | Lines236–243: final boundary check/upscaling | Check complete extent and native-resolution output, not merely a nearby edge. |
| P1 | `measure_hue`, lines71–129 | Preserve existing gates; add exclusions, perturbations and review binding. |

The historical raw-crop run returned118 values and rejected21 of139. Those118 outputs are not118 verified full-body boundaries.

### T1 — P0: preserve source truncation evidence before background labeling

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

### T2 — P0: compare biological instance identity across all proposals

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

### T3 — P1: repair initialization that can lock in an interior patch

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

### T4 — P1: replace weak evidence of local edges with full-object validation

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

### T5 — P1: keep good measurement safeguards; add the missing separation/review layers

**Location:** `measure_hue` lines89–129. The notebook already samples untouched pixels, erodes the interior, checks30 pixels and15% square coverage, screens resultant length below0.35, retains percentile ties and reports exposure. Preserve these checks; do not duplicate them with different hidden constants.

Add an optional skin-exclusion mask only after square placement. Add full remeasurement for both boundary perturbations and explicit source/crop/settings/mask hashes. Existing exposure warnings must not become automatic accuracy claims or a silent brightness correction. Use native-resolution RGB for every hue comparison.

**Tests:** calyx exclusion leaves contour area and ROI unchanged; both perturbed masks remain measurable or the observation stays unapproved; changing the source/target/mask invalidates review. Keep degrees and raw H separate, including in threshold/sensitivity reporting.

### Suggested implementation sequence

Fix source/background assumptions and target identity first, then evaluate GrabCut initialization and native-resolution boundaries. Add shared measurement/review safeguards without redesigning the square. Reuse the current tests but evaluate this standalone detector separately. Preserve its Lab palette, chroma and edge alternatives as candidate generators until comparative evidence supports removal; these are useful mechanisms, not themselves confirmed bugs.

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

- [OpenCV GrabCut initialization and foreground/background correction](https://docs.opencv.org/4.x/d8/d83/tutorial_py_grabcut.html): hard labels constrain refinement, so incorrect seeds need correction rather than additional iterations alone.
- [OpenCV HSV conventions](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html).
