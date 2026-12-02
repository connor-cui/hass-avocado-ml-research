"""Compare two new notebooks against the unchanged reference on local images and known synthetic fixtures."""
from pathlib import Path
import ast
import hashlib
import json
import os
import sys
import time

os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/image_detection/improvement_20261024'
OUT.mkdir(parents=True, exist_ok=True)
ORIGINAL = ROOT / 'image_detection/Image_Detection_Final.ipynb'
ORIGINAL_HASH = '54ad1b66c65657b065bb68bebea3310bac341ef4606c7da1cc278d589ca842e9'
cv2.setNumThreads(1)


def load_definitions(path, original=False):
    nb = json.loads(path.read_text(encoding='utf-8'))
    source = '\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type'] == 'code')
    namespace = dict(cv2=cv2, np=np)
    if original:
        tree = ast.parse(source)
        tree.body = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
        exec(compile(tree, str(path), 'exec'), namespace)
    else:
        cell = next(c for c in nb['cells'] if c['cell_type'] == 'code')
        exec(compile(''.join(cell['source']), str(path), 'exec'), namespace)
    return namespace


def fixture(hue, background, center=(117, 156), glare=False, shadow=False, clutter=False):
    height, width = 300, 420
    rng = np.random.default_rng(721)
    palettes = {'light': (235, 235, 235), 'dark': (18, 18, 18), 'blue': (170, 65, 25), 'green': (40, 110, 45), 'red': (30, 35, 175), 'texture': (110, 130, 145)}
    image = np.empty((height, width, 3), np.uint8)
    image[:] = palettes[background]
    if background == 'texture':
        noise = rng.normal(0, 14, image.shape[:2])[..., None]
        image = np.clip(image.astype(float) + noise, 0, 255).astype(np.uint8)
        for x in range(0, width, 24):
            cv2.line(image, (x, 0), (min(width - 1, x + 70), height - 1), (95, 110, 125), 2)
    if clutter:
        cv2.rectangle(image, (285, 35), (395, 105), (40, 170, 200), -1)
        cv2.rectangle(image, (300, 225), (405, 245), (25, 65, 160), -1)
    mask = np.zeros((height, width), np.uint8)
    cv2.ellipse(mask, center, (53, 88), 0, 0, 360, 255, -1)
    yy, xx = np.indices(mask.shape)
    radial = ((xx - center[0]) / 53) ** 2 + ((yy - center[1]) / 88) ** 2
    hsv = np.zeros_like(image)
    hsv[..., 0] = hue
    hsv[..., 1] = 195
    hsv[..., 2] = np.clip(215 - 55 * radial, 0, 255).astype(np.uint8)
    pixels = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    image[mask > 0] = pixels[mask > 0]
    if glare:
        cv2.ellipse(image, (center[0] - 10, center[1] - 10), (10, 25), 0, 0, 360, (250, 250, 250), -1)
    if shadow:
        dark = (xx < center[0] - 10) & (mask > 0)
        image[dark] = (image[dark].astype(float) * .14).astype(np.uint8)
    return image, mask > 0


def cases():
    for day in [0, 3, 5, 7, 9]:
        path = Path(r'C:\Users\cslha\OneDrive\Cherry_Tomato_Images') / f'Cherry_Tomato_{day}.png'
        image = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
        yield f'real_day_{day}', 'real_source', image, None, None
        for gain in [.7, 1.15]:
            changed = np.clip(np.rint(image.astype(float) * gain), 0, 255).astype(np.uint8)
            yield f'real_day_{day}_gain_{gain}', 'exposure_stress', changed, None, None
    for label, hue in [('green', 33), ('yellow', 25), ('orange', 14), ('red', 1)]:
        for background in ['light', 'dark', 'blue', 'green', 'red', 'texture']:
            image, truth = fixture(hue, background)
            yield f'{label}_{background}', 'analytic_fixture', image, truth, hue
        image, truth = fixture(hue, 'texture', glare=True, shadow=True, clutter=True)
        yield f'{label}_glare_shadow_clutter', 'analytic_fixture', image, truth, hue
    image, truth = fixture(14, 'blue', center=(285, 140))
    yield 'orange_right_of_center', 'analytic_fixture', image, truth, 14


def circular_difference(a, b):
    return (a - b + 90) % 180 - 90


def run():
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == ORIGINAL_HASH
    methods = {'original': load_definitions(ORIGINAL, original=True)}
    for name, filename in [('traditional', 'Image_Detection_Traditional_Improved.ipynb'), ('ai', 'Image_Detection_AI_Improved.ipynb')]:
        methods[name] = load_definitions(ROOT / 'image_detection' / filename)
    all_cases = list(cases())
    rows, masks, tests = [], {}, []
    for case_name, kind, image, truth, target_hue in all_cases:
        for method, namespace in methods.items():
            started = time.perf_counter()
            row = dict(case=case_name, kind=kind, method=method, error='')
            try:
                result = namespace['measure_hue'](image, return_masks=True)
                row.update(status='ok', seconds=time.perf_counter() - started, hue_opencv=result['hue_opencv'], hue_degrees=result['hue'], saturation=result['saturation'], value=result['value'], valid_pixels=result['valid_pixels'])
                assert np.isfinite([result[k] for k in ['hue', 'hue_opencv', 'saturation', 'value']]).all()
                assert result['hue'] == 2 * result['hue_opencv'] and 0 <= result['hue_opencv'] < 180
                original_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
                valid = result['valid_mask']
                assert result['saturation'] == float(original_hsv[..., 1][valid].mean())
                assert result['value'] == float(original_hsv[..., 2][valid].mean())
                independent_mean = np.angle(np.exp(1j * np.deg2rad(2 * original_hsv[..., 0][valid].astype(float))).mean()) * 90 / np.pi
                assert abs(circular_difference(result['hue_opencv'], independent_mean)) < 1e-9
                x1, y1, x2, y2 = result['roi']
                square = np.zeros(valid.shape, bool)
                square[y1:y2, x1:x2] = True
                assert not np.any(valid & (~square | ~result['fruit_mask']))
                if method != 'original':
                    clipped = float(np.mean(original_hsv[..., 2][valid] == 255))
                    assert result['clipped_pixel_fraction'] == clipped
                    assert result['exposure_warning'] == (clipped > .01)
                    row['clipped_pixel_fraction'] = clipped
                    row['exposure_warning'] = result['exposure_warning']
                masks[(case_name, method)] = result
                if truth is not None:
                    predicted = result['fruit_mask']
                    intersection = np.count_nonzero(predicted & truth)
                    row.update(iou=intersection / np.count_nonzero(predicted | truth), dice=2 * intersection / (np.count_nonzero(predicted) + np.count_nonzero(truth)), background_fraction_in_measurement=float(np.mean(~truth[result['valid_mask']])), hue_error_opencv=float(circular_difference(result['hue_opencv'], target_hue)))
            except (ValueError, cv2.error) as exc:
                row.update(status='rejected', seconds=time.perf_counter() - started, error=str(exc))
            rows.append(row)
        print(case_name, [(r['method'], r['status']) for r in rows[-3:]], flush=True)
    table = pd.DataFrame(rows)
    table['hue_drift_from_source_opencv'] = np.nan
    for index, row in table.loc[(table.kind == 'exposure_stress') & (table.status == 'ok')].iterrows():
        base_name = row['case'].split('_gain_')[0]
        base = table.loc[(table['case'] == base_name) & (table.method == row.method)]
        if len(base) == 1 and base.iloc[0].status == 'ok':
            table.loc[index, 'hue_drift_from_source_opencv'] = circular_difference(row.hue_opencv, base.iloc[0].hue_opencv)
    table.to_csv(OUT / 'comparison.csv', index=False)

    for method in ['traditional', 'ai']:
        ns = methods[method]
        assert ns['hue_error'](359., 1.) == -2.
        np.testing.assert_array_equal(ns['hue_error'](np.array([1., 359.]), 359.), [2., 0.])
        tests.append(dict(method=method, test='retained_degree_difference_helper', passed=True))
        assert abs(circular_difference(ns['circular_hue_mean']([179, 1]), 0)) < 1e-10
        try:
            ns['circular_hue_mean']([0, 90])
            raise AssertionError('Cancelled circular directions accepted')
        except ValueError:
            pass
        for label, invalid in [('empty', np.empty((0, 0, 3), np.uint8)), ('wrong_dtype', np.zeros((20, 20, 3), float)), ('blank', np.full((120, 180, 3), 128, np.uint8))]:
            try:
                ns['measure_hue'](invalid)
                raise AssertionError(f'{method} accepted {label}')
            except ValueError:
                tests.append(dict(method=method, test=label, passed=True))
        try:
            ns['analyze_image'](OUT / 'missing_image.png', show=False)
            raise AssertionError('Missing path accepted')
        except FileNotFoundError:
            tests.append(dict(method=method, test='missing_file', passed=True))
        unreadable = ROOT / 'tmp/image_detector_unreadable_fixture.png'
        unreadable.write_bytes(b'This is not an image')
        try:
            ns['analyze_image'](unreadable, show=False)
            raise AssertionError('Unreadable image accepted')
        except ValueError:
            tests.append(dict(method=method, test='unreadable_file', passed=True))
        for day in [0, 3, 5, 7, 9]:
            case_name = f'real_day_{day}'
            image = next(item[2] for item in all_cases if item[0] == case_name)
            result = ns['measure_hue'](image, return_masks=True)
            assert (case_name, method) in masks
            first = masks[(case_name, method)]
            for key in ['hue', 'hue_opencv', 'saturation', 'value', 'valid_pixels', 'roi']:
                assert result[key] == first[key], (method, day, key)
            np.testing.assert_array_equal(result['valid_mask'], first['valid_mask'])
        tests.append(dict(method=method, test='five_real_images_exact_repeatability', passed=True))
        image = all_cases[0][2]
        for label, call in [
            ('boolean_setting', lambda: ns['measure_hue'](image, square_divisor=True)),
            ('complex_hue', lambda: ns['circular_hue_mean'](np.array([1 + 2j]))),
            ('complex_point', lambda: ns['measure_hue'](image, target_point=np.array([90 + 2j, 140 + 0j]))),
            ('invalid_percentile', lambda: ns['measure_hue'](image, glare_pct=101)),
            ('off_image_point', lambda: ns['measure_hue'](image, target_point=(-1, 2))),
            ('off_fruit_square', lambda: ns['measure_hue'](image, down_shift=100)),
        ]:
            try:
                call()
                raise AssertionError(f'{method} accepted {label}')
            except ValueError:
                tests.append(dict(method=method, test=label, passed=True))
        preserved = image.copy()
        ns['measure_hue'](image)
        np.testing.assert_array_equal(image, preserved)
        tests.append(dict(method=method, test='input_pixels_unchanged', passed=True))
        first, first_mask = fixture(14, 'light')
        second, second_mask = fixture(14, 'light', center=(303, 156))
        pair = first.copy()
        pair[second_mask] = second[second_mask]
        try:
            ns['measure_hue'](pair)
            raise AssertionError(f'{method} silently chose between two equally plausible fruits')
        except ValueError:
            tests.append(dict(method=method, test='ambiguous_two_fruit_rejection', passed=True))
        chosen = ns['measure_hue'](pair, target_point=(117, 156), return_masks=True)
        assert not np.any(chosen['valid_mask'] & ~first_mask)
        assert not np.any(chosen['fruit_mask'] & second_mask)
        tests.append(dict(method=method, test='optional_point_selects_one_fruit', passed=True))
        rectangle = np.full((240, 320, 3), 235, np.uint8)
        cv2.rectangle(rectangle, (70, 50), (180, 190), (30, 40, 200), -1)
        try:
            ns['measure_hue'](rectangle)
            raise AssertionError(f'{method} accepted an obvious rectangular non-fruit')
        except ValueError:
            tests.append(dict(method=method, test='rectangular_object_rejection', passed=True))
        enlarged = cv2.resize(first, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
        large_result = ns['measure_hue'](enlarged, target_point=(351, 468))
        assert abs(circular_difference(large_result['hue_opencv'], 14)) < 1e-6
        tests.append(dict(method=method, test='large_image_and_point_scaling', passed=True))

    selected = [item for item in all_cases if item[1] == 'real_source' or item[0] in ['green_red', 'yellow_texture', 'orange_right_of_center', 'red_glare_shadow_clutter']]
    fig, axes = plt.subplots(len(selected), 4, figsize=(12, 2.7 * len(selected)))
    for row_index, (name, kind, image, truth, _) in enumerate(selected):
        axes[row_index, 0].imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        axes[row_index, 0].set_title(name, fontsize=9)
        for column, method in enumerate(methods, 1):
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            result = masks.get((name, method))
            if result is None:
                axes[row_index, column].imshow(rgb)
                axes[row_index, column].set_title(f'{method}: rejected', fontsize=9)
            else:
                contours, _ = cv2.findContours(result['fruit_mask'].astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                cv2.drawContours(rgb, contours, -1, (0, 240, 255), 2)
                x1, y1, x2, y2 = result['roi']
                cv2.rectangle(rgb, (x1, y1), (x2 - 1, y2 - 1), (255, 0, 220), 1)
                axes[row_index, column].imshow(rgb)
                axes[row_index, column].set_title(f"{method}: H={result['hue_opencv']:.2f}", fontsize=9)
        for ax in axes[row_index]:
            ax.axis('off')
    fig.tight_layout()
    fig.savefig(OUT / 'comparison_overlays.png', dpi=110)
    plt.close(fig)
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == ORIGINAL_HASH
    summary = dict(original_sha256=ORIGINAL_HASH, original_byte_identical=True, versions=dict(python=sys.version, opencv=cv2.__version__, numpy=np.__version__), inference='Actual pretrained U2NETP ONNX through OpenCV DNN CPU', cases=len(all_cases), method_results=len(rows), checks=tests, interpretation='IoU/Dice apply only to analytic fixtures with known ellipse masks, not to the five real photographs. No natural-background accuracy is asserted.', statistics=table.groupby(['method', 'kind']).agg(attempted=('status', 'size'), accepted=('status', lambda s: int((s == 'ok').sum())), mean_seconds=('seconds', 'mean')).reset_index().to_dict('records'))
    (OUT / 'verification.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary['statistics'], indent=2))


if __name__ == '__main__':
    run()
