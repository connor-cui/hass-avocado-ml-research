# Current image detection workflow

The three notebooks in this folder remain comparison baselines. For the reviewed published-photo dataset, run `scripts/process_wt_images.py` from the project root with `.venv/Scripts/python.exe`.

The current [visual audit and root-cause notes](../results/image_detection/wt_research/contour_audit_20261027/AUDIT.md) explain the code repairs, four additional rejected masks and remaining boundary limits. The [current gallery](../results/image_detection/wt_research/mask_review.html) shows the unchanged source crop, approximate boundary and actual sampled pixels.90 retained crops yield57 group/day photographic hues;49 candidates remain excluded. The original536 source observations are retained.

Do not run the historical `audit_wt_masks.py adopt-review` or `publish` actions to refresh the current result: they encode the25 October94-photo/60-date decision set. Review changes explicitly and use the current ledger; automatic output is not human approval. Uncertain hidden boundaries are not pixel ground truth.
