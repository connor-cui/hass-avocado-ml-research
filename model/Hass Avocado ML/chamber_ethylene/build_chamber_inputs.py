
"""Rebuild chamber outlet traces from the native figures and checked marker centers."""

import csv
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from trace_shapes import detected_axes, detected_markers

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
PAPER = PROJECT / "papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf"
DOI = "https://doi.org/10.1016/j.postharvbio.2017.10.002"
PAPER_HASH = "f2a13c2edbd5f60858be4436ec5a81e33e29a88b8e3af728f17df4750d0a6fa3"
IMAGE_HASHES = {
    "figure_2.png": "4106dc1d68973548b1c523531ee46b5d5422099146fe243dadda6199f575e22f",
    "figure_8a.png": "bd3dbb70af6b414b32b820b8dbf9ac4d38030764ef0447f43bd237ae722f987c",
}
# Table 1 numbers identify barrels, even when a barrel has no retained response rows.
CONDITIONS = {
    "cal20_air": (1, "cal20", 20, "<0.05", "black"),
    "cal20_1": (2, "cal20", 20, "1", "blue"),
    "cal20_10": (3, "cal20", 20, "10", "red"),
    "cal10_air": (4, "cal10", 10, "<0.05", "black"),
    "cal10_1": (5, "cal10", 10, "1", "blue"),
    "cal10_10": (6, "cal10", 10, "10", "red"),
    "cal05_air": (7, "cal05", 5, "<0.05", "black"),
    "cal05_1": (8, "cal05", 5, "1", "blue"),
    "cal05_10": (9, "cal05", 5, "10", "red"),
    "val20": (10, "val", 20, "0.06", "red"),
    "val10": (11, "val", 10, "0.06", "blue"),
    "val05": (12, "val", 5, "0.06", "black"),
}
START_BOUNDS = {"cal20_air": 0.8, "cal10_air": 0.8, "cal05_air": 0.8, "val20": 1.5, "val10": 1.5, "val05": 1.5}
PARTIAL = {
    ("cal20_air", 5): "Circle shares space with the square.",
    ("cal20_air", 7): "Circle shares space with the triangle.",
    ("cal10_air", 5): "Circle touches the axis and sits below the square.",
    ("cal05_1", 3): "Square is partly behind the red triangle.",
    ("cal05_10", 3): "Triangle touches the square.",
}
TRACE_NAMES = {"A": "manual center on native pixels, two visual ticks per axis",
               "B": "automatic multi-tick fit and outline matching, with visual candidate review"}
AXIS_TOLERANCE_DAYS = 0.25
AGREEMENT_U_L_L = 0.65
DAYS_REQUIRED = {5: 25, 10: 14, 20: 8}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def barrel_metadata(key, inventory):
    number, panel, temp, inlet, color = CONDITIONS[key]
    validation = panel == "val"
    response_panel = "8B" if validation else "3"
    series = [s for s in inventory if s["figure"] == response_panel
              and s["assay_temp_C"] == temp and str(s["inlet_or_gas_context"]) == inlet]
    expected_matches = 0 if key == "val05" else 1
    require(len(series) == expected_matches, f"Unexpected series match for {key}.")
    series = series[0] if series else None
    if series:
        require(series["clock"] == "Days in storage" and series["rate_unit"] == "nmol/kg/s",
                f"Response clock or units changed for {key}.")
    meta = {
        "barrel_id": f"GWA18-T{number:02d}", "series_id": series["series_id"] if series else "",
        "condition": key, "experiment": "validation" if validation else "calibration",
        "figure_panel": "8A" if validation else f"2 {temp} C", "source_page": 20 if validation else 16,
        "storage_temp_C": temp, "nominal_inlet_uL_L": inlet,
        "flow_mL_min": "30–40" if validation else "100", "fruit_count": 20,
        "relative_humidity_percent": 85, "barrel_capacity_L": "" if validation else 13,
        "approx_free_gas_L": "" if validation else 10, "response_role": "none in frozen audit" if not series
        else "locked same-harvest check" if validation else "development",
        "source": "Gwanpua, Qian and East (2018)", "source_reference": DOI,
    }
    last_required = max(series["source_days"]) if series else DAYS_REQUIRED[temp]
    return meta, last_required, color


def manual_axes(anchors):
    return {panel: (np.polyfit(px, day, 1), np.polyfit(py, conc, 1))
            for panel, (px, day, py, conc) in anchors.items()}


def raw_trace(key, meta, centers, axes, method, scores=None):
    panel = CONDITIONS[key][1]
    time_axis, concentration_axis = axes[panel]
    rows = {}
    # Sort by day and then concentration. The two day-19 triangles keep separate marker numbers.
    counts = Counter()
    for x, y in sorted(centers, key=lambda p: (round(np.polyval(time_axis, p[0])), -p[1])):
        axis_day = float(np.polyval(time_axis, x))
        day = round(axis_day)
        require(abs(axis_day - day) < AXIS_TOLERANCE_DAYS, f"{key} marker does not align with a day: {x}, {y}")
        counts[day] += 1
        number = counts[day]
        issue = point_issue(key, day)
        axis_value = float(np.polyval(concentration_axis, y))
        row = {**meta, "day": day, "time_unit": "day", "clock": "storage day since barrel assignment",
               "marker_on_day": number, "x_native_px": x, "y_native_px": y,
               "axis_read_day": round(axis_day, 5), "axis_read_outlet_uL_L": round(axis_value, 5),
               "concentration_unit": "µL/L", "gas_role": "measured barrel outlet",
               "extraction_pass": method, "extraction_method": TRACE_NAMES[method],
               "marker_confidence": "limited" if issue else "distinct", "ambiguity": issue,
               "shape_score": scores[(x, y)] if scores is not None else ""}
        rows[(day, number)] = row
    return rows


def point_issue(key, day):
    if key in START_BOUNDS and day == 0:
        return "Day-zero markers overlap at the axis. Use a bound, without an exact concentration."
    if key == "cal05_air":
        return "Only part of the circle is visible under the squares or axis."
    if key == "cal05_10" and day == 19:
        return "Two separate triangle centers share the same plotted day."
    return PARTIAL.get((key, day), "")


def reconcile(key, meta, first, second, concentration_per_pixel):
    comparison, points = [], []
    for day, marker in sorted(first.keys() | second.keys()):
        a = first.get((day, marker))
        b = second.get((day, marker))
        value_a = a["axis_read_outlet_uL_L"] if a else None
        value_b = b["axis_read_outlet_uL_L"] if b else None
        diff = abs(value_a - value_b) if a and b else None
        day_diff = abs(a["axis_read_day"] - b["axis_read_day"]) if a and b else None
        start_overlap = day == 0 and key in START_BOUNDS
        require(diff is not None or start_overlap, f"Unmatched trace for {key} day {day}.")
        require(diff is None or diff <= AGREEMENT_U_L_L, f"Review large concentration difference for {key} day {day}.")
        require(day_diff is None or day_diff < AXIS_TOLERANCE_DAYS, f"Review time disagreement for {key} day {day}.")
        base = {**meta, "day": day, "marker_on_day": marker}
        comparison.append({**base, "trace_A_outlet_uL_L": value_a, "trace_B_outlet_uL_L": value_b,
                           "abs_difference_uL_L": round(diff, 5) if diff is not None else None,
                           "abs_difference_days": round(day_diff, 5) if day_diff is not None else None,
                           "match": "paired" if a and b else "one trace only; overlap"})
        ambiguity = point_issue(key, day)
        if start_overlap:
            central = None
            lower, upper = 0, START_BOUNDS[key]
            status = "bounded_start"
        else:
            # Use both center reads. Allow an extra two native pixels, or four for a partial marker.
            pad = concentration_per_pixel * (4 if ambiguity else 2)
            lower = max(0, min(value_a, value_b) - pad)
            upper = max(0, max(value_a, value_b) + pad)
            central = max(0, (value_a + value_b) / 2)
            status = "duplicate_day" if key == "cal05_10" and day == 19 else "limited" if ambiguity else "paired"
        points.append({**base, "outlet_uL_L": round(central, 4) if central is not None else None,
                       "trace_lower_uL_L": round(lower, 4), "trace_upper_uL_L": round(upper, 4),
                       "status": status, "ambiguity": ambiguity, "concentration_unit": "µL/L",
                       "gas_role": "measured barrel outlet", "clock": "storage day since barrel assignment",
                       "time_unit": "day"})
    return comparison, points


def assemble_history(key, meta, points, last_required):
    by_day = defaultdict(list)
    for row in points:
        by_day[row["day"]].append(row)
    end = max(by_day)
    bounds = key in START_BOUNDS or key == "cal05_10"
    if key == "cal05_air":
        state = "not_ready"
        decision = "Only partial circles on days 0, 4, 11 and 15. Later circles and day-25 outlet cannot be separated."
    elif key == "cal05_10":
        state = "assumptions_required"
        decision = "Two concentrations at day 19. Use the lower and upper observed-marker bounds as separate knots."
    elif key in START_BOUNDS:
        state = "assumptions_required"
        decision = f"Day-zero outlet overlaps other marks. Run both start bounds, 0 and {START_BOUNDS[key]:g} µL/L."
    else:
        state = "ready"
        decision = "Distinct paired markers span the required interval. Graph resolution limits precision."
    if state != "not_ready":
        require(min(by_day) == 0 and end >= last_required, f"{key} lacks plotted support for replay.")
    coverage = {**meta, "required_start_day": 0, "required_last_day": last_required, "first_plotted_day": min(by_day),
                "first_resolved_center_day": min(r["day"] for r in points if r["outlet_uL_L"] is not None),
                "last_resolved_center_day": end, "distinct_days": len(by_day), "readiness": state, "decision": decision}
    if state == "not_ready":
        return coverage, []

    variants = ("assumption_low", "assumption_high") if bounds else ("measured_trace",)
    factor = 1e-6 * 101325 / (8.314462618 * (meta["storage_temp_C"] + 273.15))
    knots = []
    for variant in variants:
        for day, group in sorted(by_day.items()):
            point = group[0]
            if len(group) > 1 or point["status"] == "bounded_start":
                require(variant != "measured_trace", "Ambiguous knot needs a scenario.")
                value = (min(row["trace_lower_uL_L"] for row in group) if variant == "assumption_low"
                         else max(row["trace_upper_uL_L"] for row in group))
                origin = "assumption from trace bounds"
            else:
                value = point["outlet_uL_L"]
                origin = "paired marker center"
            require(value is not None and value >= 0, f"Invalid history knot for {key}.")
            knots.append({**meta, "variant": variant, "day": day, "outlet_uL_L": value,
                          "outlet_mol_m3": float(value * factor), "knot_origin": origin, "interpolation": "linear",
                          "clock": "storage day since barrel assignment", "time_unit": "day"})
    return coverage, knots


def write_table(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot_overlays(images, a_rows, b_rows):
    for page, filename in ((5, "overlay_figure_2.png"), (9, "overlay_figure_8a.png")):
        fig, axis = plt.subplots(figsize=(13, 7 if page == 5 else 6), layout="constrained")
        axis.imshow(images[page])
        for rows, color, marker, name in ((a_rows, "#00966e", "+", "A: manual center"),
                                          (b_rows, "#9721ad", "x", "B: outline fit")):
            selected = [r for r in rows if r["source_page"] == page + 11]
            axis.scatter([r["x_native_px"] for r in selected], [r["y_native_px"] for r in selected],
                         c=color, marker=marker, s=36, linewidths=1, label=name)
        axis.set_title(f"Gwanpua Figure {'2' if page == 5 else '8A'} · independent reads on native pixels")
        axis.legend(loc="upper center", bbox_to_anchor=(.5, -.02), ncol=2)
        axis.axis("off")
        fig.savefig(HERE / filename, dpi=175)
        plt.close(fig)


def plot_histories(points, knots):
    colors = {"black": "#343434", "blue": "#275fb3", "red": "#ad4039"}
    fig, panels = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for panel, axis in zip(("cal20", "cal10", "cal05", "val"), panels.flat):
        for key, (_, layout, temp, inlet, shade) in CONDITIONS.items():
            if layout != panel:
                continue
            label = f"{temp} °C" if panel == "val" else f"Inlet {inlet} µL/L"
            color = colors[shade]
            measured = [r for r in points if r["condition"] == key and r["outlet_uL_L"] is not None]
            history = [r for r in knots if r["condition"] == key]
            axis.scatter([r["day"] for r in measured], [r["outlet_uL_L"] for r in measured],
                         color=color, s=14, zorder=3, marker="x" if not history else "o")
            for variant in dict.fromkeys(r["variant"] for r in history):
                series = [r for r in history if r["variant"] == variant]
                axis.plot([r["day"] for r in series], [r["outlet_uL_L"] for r in series], color=color,
                          linestyle="-" if variant == "measured_trace" else "--",
                          label=label if variant != "assumption_high" else None)
            if not history:
                axis.scatter([], [], color=color, marker="x", label=label + " (partial)")
        title = "Validation · inlet 0.06 µL/L" if panel == "val" else f"Calibration · {int(panel[-2:])} °C"
        axis.set(title=title, xlabel="Storage day", ylabel="Measured outlet (µL/L)", ylim=(0, None))
        if panel == "cal05":
            axis.legend(fontsize=8, loc="center left", bbox_to_anchor=(.28, .29))
        else:
            axis.legend(fontsize=8)
    fig.suptitle("Hass avocado chamber ethylene\nPoints are traced markers. Dashed lines use stated bounds.")
    fig.savefig(HERE / "chamber_histories.png", dpi=180)
    plt.close(fig)


def main():
    require(fingerprint(PAPER) == PAPER_HASH, "Paper hash differs from the reviewed copy.")
    for filename, expected in IMAGE_HASHES.items():
        require(fingerprint(HERE / "source" / filename) == expected, f"Figure hash changed for {filename}.")
    images = {page: np.asarray(Image.open(HERE / "source" / filename).convert("RGB"))
              for page, filename in ((5, "figure_2.png"), (9, "figure_8a.png"))}
    coordinates = json.loads((HERE / "trace_coordinates.json").read_bytes())
    # Use the series inventory for IDs and end days. It contains no response values.
    inventory_path = HERE.parent / "verification.json"
    inventory = json.loads(inventory_path.read_bytes())["data"]["series"]
    first_axes = manual_axes(coordinates["manual_axis_anchors"])
    second_axes = detected_axes(images)
    candidates = detected_markers(images, second_axes)
    raw_a, raw_b, comparisons, points, coverage, histories = [], [], [], [], [], []

    for key, (_, panel, _, _, _) in CONDITIONS.items():
        meta, end, color = barrel_metadata(key, inventory)
        manual = coordinates["manual_centers"][key]
        automatic = coordinates["accepted_shape_centers"][key]
        scores = {(x, y): score for x, y, score in candidates[panel][color]}
        require(all(tuple(point) in scores for point in automatic), f"A selected shape is no longer detectable in {key}.")
        a = raw_trace(key, meta, manual, first_axes, "A")
        b = raw_trace(key, meta, automatic, second_axes, "B", scores)
        compared, checked = reconcile(key, meta, a, b, abs(second_axes[panel][1][0]))
        decision, history = assemble_history(key, meta, checked, end)
        raw_a.extend(a.values())
        raw_b.extend(b.values())
        comparisons.extend(compared)
        points.extend(checked)
        coverage.append(decision)
        histories.extend(history)

    for name, rows in (("trace_a.csv", raw_a), ("trace_b.csv", raw_b), ("trace_comparison.csv", comparisons),
                       ("reconciled_points.csv", points), ("coverage.csv", coverage), ("histories.csv", histories)):
        write_table(name, rows)
    plot_overlays(images, raw_a, raw_b)
    plot_histories(points, histories)
    record = {"paper_sha256": PAPER_HASH, "figure_sha256": IMAGE_HASHES,
              "step_1_inventory_sha256": fingerprint(inventory_path),
              "coordinates_sha256": fingerprint(HERE / "trace_coordinates.json"),
              "axis_calibration_b": {k: [x.tolist(), y.tolist()] for k, (x, y) in second_axes.items()},
              "trace_counts": {"a": len(raw_a), "b": len(raw_b), "compared": len(comparisons),
                               "paired": sum(r["match"] == "paired" for r in comparisons)},
              "maximum_pair_difference_uL_L": max(r["abs_difference_uL_L"] for r in comparisons if r["match"] == "paired"),
              "maximum_pair_difference_days": max(r["abs_difference_days"] for r in comparisons if r["match"] == "paired"),
              "readiness": dict(Counter(r["readiness"] for r in coverage)), "interpolation": "linear within support only",
              "history_rows": len(histories), "pressure_Pa": 101325, "reference_temperature_offset_K": 273.15,
              "files": {name: fingerprint(HERE / name) for name in ("trace_a.csv", "trace_b.csv",
                        "trace_comparison.csv", "reconciled_points.csv", "coverage.csv", "histories.csv")}}
    (HERE / "verification.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: record[k] for k in ("trace_counts", "maximum_pair_difference_uL_L",
                                          "maximum_pair_difference_days", "readiness", "history_rows")}, indent=2))


if __name__ == "__main__":
    main()



