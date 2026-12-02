# Pretrained AI detector: detailed implementation and validation notes

Updated 27 October 2026. Target: [Image_Detection_AI_Improved.ipynb](Image_Detection_AI_Improved.ipynb).

**Scope:** these are instructions for a future code change. This refinement changes documentation only. The three detector notebooks remain unchanged; the protected original must remain recoverable. Existing repairs in `scripts/process_wt_images.py` do not imply the standalone notebook has those repairs.

**Code coordinates:** “cell 2” means the second notebook cell, JSON index 1, which is the main Python code cell. Line numbers are relative to that cell, not to the notebook's JSON file. Locate by the quoted expression/function as well as the line number. After edits, regenerate these coordinates. Baseline SHA-256: `c5fb202bdd4a4e720ce0f91c7ef6cdf2e6147576aed339e4719464243dac066f`.

**Evidence:** the historical raw-crop run and the later reviewed extraction are different workflows. The current reviewed result is 90 retained crops, 49 exclusions and 57 group/day photographic hues from 139 candidates. These are not 90 independent ethylene measurements or a segmentation-accuracy score. The [27 October audit](../results/image_detection/wt_research/contour_audit_20261027/AUDIT.md) and [gallery](../results/image_detection/wt_research/mask_review.html) contain the visual evidence. Human/assistant review of soft visible edges is not independent pixel-perfect ground truth.

**Priority:** P0 blocks use as an automatically trusted measurement; P1 improves and validates segmentation; P2 improves reproducibility. Optimize correct fruit identity and uncontaminated skin sampling first, then usable coverage. A method that rejects everything is not a successful detector. Report error and abstention together. No current evidence establishes universally optimal thresholds.

## Code map and recommended patch order

| Priority | Exact target in code cell 2 | Required outcome |
| --- | --- | --- |
| P0 | `select_component`, lines41–70 | A salient region must be tied to one intended fruit, with source completeness checked. |
| P0 | `segment_tomato`, lines202–211 | Keep relative saliency separate from calibrated confidence and measurement acceptance. |
| P1 | Lines196–210: resize, normalization and morphology | Quantify boundary sensitivity and verify parity with the cached model's reference. |
| P1 | `measure_hue`, lines72–130 | Add skin exclusions, full perturbation checks and persistent review binding. |
| P2 | `MODEL_PATH` and `get_network`, lines175–189 | Make execution portable without weakening weight provenance. |
| P2 | Future fine-tuning/evaluation | Require independent segmentation labels and source-grouped testing first. |

Historical raw-crop inference returned133 values and rejected6 of139. U2NETP is a pretrained foreground-saliency model here, not a tomato-instance model trained or independently validated on this dataset. The later reviewed90 masks must not be attributed to automatic U2NETP accuracy.

### A1 — P0: distinguish salient foreground from the intended fruit instance

**Locations:** `select_component` lines41–70; final call at line211.

**Confirmed behavior:** component ranking uses area/shape, permits contact with one or two crop edges and selects the top candidate when the score gap is large enough. A score gap does not establish fruit identity. The model can include calyx, joined fruit or another prominent object as foreground.

**Change:** retain the validated `target_point` option and add a reviewed guide/instance association when needed. Select by intended-instance agreement before geometric plausibility. If multiple connected fruit remain inseparable, abstain instead of calling the whole blob one fruit. Check source completeness before inference and candidate contact before erosion. A clipped input cannot become complete merely because the output mask shrinks inward. Do not assume a target point alone proves the selected mask's full extent.

**Tests:** a small targeted fruit beside a larger salient object stays the target; a highlighted calyx is not silently selected as the body; one-edge truncation is rejected or explicitly requires review; joined fruit cannot pass without defensible instance separation. Use the published cherry and Salas crop cases for regression, without assuming their exact output is identical under every detector.

### A2 — P0: preserve saliency diagnostics and avoid false confidence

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

### A3 — P1: verify preprocessing/output parity before changing model behavior

**Location:** lines196–202: RGB/Lanczos320x320 resize, per-image maximum scaling, channel normalization, tensor layout and first-output selection. Lines208–210 resize the relative map to original size and close it morphologically.

**Required experiment:** freeze cached weights/checksum and compare the intended output against its reference implementation on a fixed set of source images. Confirm BGR→RGB order, shape, normalization, interpolation and output-head identity. Assert a finite two-dimensional map of the expected size before postprocessing. The present first-output index is an explicit behavior to verify, not a demonstrated wrong output. Do not switch it without parity evidence.

**Potential limitations to quantify:** square resizing can distort aspect ratio; closing can join narrow gaps or absorb thin calyx; resizing back can move small-crop boundaries. These are testable risks, not proof that letterboxing or a different model will improve results. Compare the existing resize with a padding alternative only as a separately evaluated experiment; if padding is used, reverse it exactly before native-resolution sampling. Never measure hue on the320x320 network input or manufacture resolution by upscaling a tiny published crop.

**Tests:** wide/elongated fruit, tiny fruit, adjacent fruit separated by a narrow gap, and glare at the body edge; log masks before/after resizing and morphology. Check whether native contours, centroid and ROI change, not just whether the model returns a map.

### A4 — P1: separate saliency geometry, skin exclusions and approval

**Location:** `measure_hue` lines89–130. Existing original-pixel sampling, interior erosion,30-pixel/15% coverage gates, circular resultant screening, percentile ties and exposure diagnostics should remain.

Add a distinct calyx/scar exclusion mask after geometric square placement. Foreground saliency including a calyx is not necessarily a model error, but using that calyx for skin hue is a measurement error. If it changes body geometry or square placement, review the body annotation separately. Add full remeasurement under erosion/dilation and bind final acceptance to source/crop, model hash, preprocessing, target, thresholds and actual body/valid-pixel hashes. An altered threshold or model must invalidate previous review.

**Tests:** adding the same skin exclusion leaves body/ROI unchanged; both perturbations must be measurable; changed weights, target or actual masks cannot inherit approval; the output still distinguishes raw OpenCV H and degree-valued hue. Exposure diagnostics do not correct unknown publication lighting.

### A5 — P2: remove machine-specific paths and preserve model identity

Code cell 2, lines 175–178:

```python
MODEL_PATH = Path(r"D:\Connor's_Drive\Codex_Editing\data\models\u2netp\u2netp.onnx")
MODEL_SHA256 = "309c8469258dda742793dce0ebea8e6dd393174f89934733ecc8b14c76f4ddd8"
_NETWORK = None

```
**Change:** resolve the default weight path from an explicit project root or user-supplied path, keeping the verified SHA-256 requirement and offline missing-file error. Pass or cache model identity with the loaded network so changing a path/checksum cannot silently reuse a previously cached network. Preserve CPU/backend settings in the run record. Test successful loading, a missing file, wrong checksum and explicitly changed model identity. Portability work must not introduce an automatic network download or alter global settings.

### A6 — P2: choose adaptation only after measuring the failure

Before fine-tuning, build an independent visible-mask benchmark, mark ambiguous regions, and split by publication/source. Establish whether errors come from instance identity, clipping, label quality or the saliency model. Fine-tuning cannot recover pixels missing from a source figure.90 retained photos support57 group/day hue rows, not90 independent emission labels; augmented copies do not add independent source conditions. A hue regressor trained on this detector's own derived hues would learn its behavior and bias, not independently validate ethylene biology.

Promote a new model only if the held-out error/coverage tradeoff improves against both the frozen saliency baseline and the traditional method. Freeze all development choices before the final comparison, report source-specific failures and preserve old weights and outputs.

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

- [rembg U2NETP session source](https://github.com/danielgatis/rembg/blob/main/rembg/sessions/u2netp.py): reference the implementation/version compatible with the cached export; the current upstream page alone does not prove parity with an older ONNX file.
- [OpenCV HSV conventions](https://docs.opencv.org/4.x/de/d25/imgproc_color_conversions.html).
- [Grouped cross-validation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html).
