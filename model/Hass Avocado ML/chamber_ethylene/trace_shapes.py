
import cv2
import numpy as np
from scipy.ndimage import label, maximum_filter

PANELS = {"cal20": (5, 81, 332, 10), "cal10": (5, 346, 604, 14),
          "cal05": (5, 615, 875, 25), "val": (9, 104, 618, 25)}


def tick_centers(counts, minimum, offset):
    marks, count = label(counts >= minimum)
    return [np.flatnonzero(marks == i).mean() + offset for i in range(1, count + 1)]


def detected_axes(images):
    cal = images[5].max(2) < 110
    val = images[9].max(2) < 110
    cal_x = tick_centers(cal[1:6, 76:878].sum(axis=0), 2, 76)
    val_x = tick_centers(val[3:8, 110:626].sum(axis=0), 2, 110)
    cal_y = tick_centers(cal[:483, 70:75].sum(axis=1), 2, 0)
    val_y = tick_centers(val[:310, 104:110].sum(axis=1), 2, 0)
    assert (len(cal_x), len(val_x), len(cal_y), len(val_y)) == (10, 6, 7, 5)
    axes = {}
    x_groups = [("cal20", cal_x[:3], [0, 5, 10]), ("cal10", cal_x[3:7], [0, 5, 10, 15]),
                ("cal05", cal_x[7:], [0, 10, 20]), ("val", val_x, [0, 5, 10, 15, 20, 25])]
    for key, pixels, days in x_groups:
        y_px = val_y if key == "val" else cal_y
        y_units = [50, 40, 30, 20, 10] if key == "val" else [60, 50, 40, 30, 20, 10, 0]
        axes[key] = (np.polyfit(pixels, days, 1), np.polyfit(y_px, y_units, 1))
    return axes


def shape_scores(image, color, figure):
    red, green, blue = image.astype(np.float32).transpose(2, 0, 1)
    if color == "red":
        mask = np.clip((red - np.maximum(green, blue) - 16) / 75, 0, 1)
    elif color == "blue":
        mask = np.clip((blue - np.maximum(red, green) - 15) / 76, 0, 1)
    else:
        mask = np.clip((240 - (red + green + blue) / 3) / 140, 0, 1)
        mask *= (image.max(2) - image.min(2)) < 48
    extent = 11
    size = 2 * extent + 1
    results = []
    for adjust in (-1, 0, 1):
        template = np.zeros((size, size), np.uint8)
        m = extent
        if color == "red":
            half_width = (6 if figure == 5 else 8) + adjust
            tip = (7 if figure == 5 else 9) + adjust
            base = (4 if figure == 5 else 5) + adjust
            vertices = [(m, m-tip), (m-half_width, m+base), (m+half_width, m+base)]
            cv2.polylines(template, [np.array(vertices)], True, 255, 2, cv2.LINE_AA)
        elif color == "blue":
            radius = (4 if figure == 5 else 5) + adjust
            cv2.rectangle(template, (m-radius,m-radius), (m+radius,m+radius), 255, 2, cv2.LINE_AA)
        else:
            radius = (5 if figure == 5 else 7) + adjust
            cv2.circle(template, (m,m), radius, 255, 2, cv2.LINE_AA)
        padded = np.pad(mask, extent)
        outline = template.astype(np.float32) / 255
        correlation = cv2.matchTemplate(padded, outline, cv2.TM_CCOEFF_NORMED)
        ink = cv2.matchTemplate(padded, outline, cv2.TM_CCORR) / outline.sum()
        correlation[ink < (0.22 if color == "black" else 0.24)] = 0
        results.append(correlation)
    return np.max(results, axis=0)


def detected_markers(images, axes):
    results = {}
    for panel, (page, x0, x1, max_day) in PANELS.items():
        # Scan each panel without using the other pass's marker coordinates.
        image = images[page]
        bottom = 490 if page == 5 else 381
        scores_by_color = {}
        for color in ("black", "blue", "red"):
            scores = shape_scores(image[:bottom, x0:x1], color, page)
            peak = (scores == maximum_filter(scores, size=(11,11))) & (scores > (0.25 if color == 'black' else 0.32))
            y_px, x_local = np.where(peak)
            points = []
            for y, x in zip(y_px, x_local + x0):
                day = np.polyval(axes[panel][0], x)
                value = np.polyval(axes[panel][1], y)
                if (0 <= round(day) <= max_day and abs(day-round(day)) <= .25
                        and -1.3 <= value <= (60 if page == 5 else 50)):
                    points.append([int(x),int(y),round(float(scores[y,x-x0]),4)])
            scores_by_color[color] = points
        results[panel] = scores_by_color
    return results

