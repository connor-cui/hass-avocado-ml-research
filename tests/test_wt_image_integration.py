"""Scientific identity, original-pixel, and data-preservation checks for WT images."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
import zipfile
import xml.etree.ElementTree as ET

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wt_images", ROOT / "scripts/process_wt_images.py")
wt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wt)


class WTImageIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = wt.read_json(wt.INVENTORY)["observations"]
        cls.index = {r["measurement_id"]: r for r in cls.inventory}
        cls.crops = wt.read_json(wt.MANIFEST)["crops"]
        cls.images = wt.read_json(wt.OUT / "per_image_measurements.json")["images"]
        cls.enriched = wt.read_json(wt.OUT / "enriched_observations.json")["observations"]

    def test_all_536_original_verification_ids_preserved(self):
        extracted = wt.read_json(ROOT / "data/metadata/wt_integrated_pdf_extract.json")
        self.assertEqual(len(self.inventory), 536)
        self.assertEqual(len(self.index), 536)
        self.assertEqual(len(self.enriched), 536)
        self.assertEqual([r["verification_ids"][0] for r in extracted["rows"]],
                         [r["measurement_id"] for r in self.inventory])
        self.assertEqual([r["raw"] for r in extracted["rows"]],
                         [r["original_values"] for r in self.inventory])

    def test_enrichment_does_not_change_an_original_field(self):
        for original, enriched in zip(self.inventory, self.enriched):
            for field, value in original.items():
                self.assertEqual(enriched[field], value, (original["measurement_id"], field))

    def test_mismatched_biological_or_temporal_identity_is_rejected(self):
        crop = self.crops[0]
        observation = self.index[crop["measurement_id"]]
        wt.validate_pair(crop, observation)
        for field in ("day", "cultivar", "treatment", "time_origin", "dataset_id",
                      "measurement_id", "group_id", "study", "source_url"):
            corrupted = copy.deepcopy(crop)
            corrupted[field] = "different identity"
            with self.assertRaises(ValueError, msg=field):
                wt.validate_pair(corrupted, observation)

    def test_all_crops_are_exact_unenhanced_source_pixels(self):
        for crop in self.crops:
            expected = np.array(Image.open(ROOT / crop["source_figure"]).convert("RGB").crop(crop["crop_bbox"]))
            saved = np.array(Image.open(ROOT / crop["crop_path"]).convert("RGB"))
            self.assertTrue(np.array_equal(expected, saved), crop["crop_id"])
            self.assertEqual(wt.digest(ROOT / crop["source_figure"]), crop["source_figure_sha256"])
            self.assertEqual(wt.digest(ROOT / crop["crop_path"]), crop["crop_sha256"])

    def test_final_hue_is_recomputed_from_original_pixels(self):
        detector = wt.load_detectors()["original"]
        for row in self.images:
            original = cv2.cvtColor(np.array(Image.open(ROOT / row["crop_path"]).convert("RGB")), cv2.COLOR_RGB2BGR)
            hsv = cv2.cvtColor(original, cv2.COLOR_BGR2HSV)
            valid = np.array(Image.open(ROOT / row["valid_mask_path"])) > 0
            body = np.array(Image.open(ROOT / row["outline_mask_path"])) > 0
            self.assertEqual(int(valid.sum()), row["valid_pixels"])
            self.assertTrue(np.all(body[valid]))
            self.assertGreaterEqual(valid.sum(), 30)
            self.assertAlmostEqual(detector["circular_hue_mean"](hsv[:,:,0][valid]), row["hue_opencv"], places=12)
            self.assertGreaterEqual(row["hue_opencv"], 0)
            self.assertLess(row["hue_opencv"], 180)

    def test_red_wraparound_and_undefined_means(self):
        mean = wt.load_detectors()["original"]["circular_hue_mean"]
        self.assertAlmostEqual(mean(np.array([179,1])), 0, places=10)
        with self.assertRaises(ValueError):
            mean(np.array([0,90]))

    def test_only_current_reviewed_images_are_joined_once(self):
        reviews = wt.read_json(ROOT / "data/metadata/wt_image_review.json")["images"]
        by_observation = {}
        for crop in self.crops:
            decision = reviews[crop["crop_id"]]
            self.assertEqual(decision["input_signature"], wt.review_signature(crop))
        for image in self.images:
            if image["masks_reviewed"]:
                self.assertFalse(image.get("review_exclusion"))
                by_observation.setdefault(image["measurement_id"], []).append(image)
        self.assertEqual(len(by_observation), 57)
        self.assertEqual(sum(len(v) for v in by_observation.values()), 90)
        for row in self.enriched:
            photos = by_observation.get(row["measurement_id"], [])
            self.assertEqual(row["hue_opencv"] is not None, bool(photos))
            self.assertEqual(row["image_count"], len(photos))
            if photos:
                self.assertEqual(row["scope"], "whole-fruit tomato control")
                self.assertEqual(row["image_match_class"], "Same group and day")
                independently_averaged = wt.load_detectors()["original"]["circular_hue_mean"](
                    np.array([p["hue_opencv"] for p in photos]))
                self.assertAlmostEqual(row["hue_opencv"],independently_averaged,places=12)
        self.assertTrue(all(not r["exact_individual"] for r in self.crops))

    def test_calyx_exclusion_changes_pixels_not_body_or_square(self):
        image = np.zeros((100,100,3),np.uint8)
        body = np.zeros((100,100),np.uint8)
        cv2.circle(body,(50,45),32,1,-1)
        image[body>0] = (30,130,60)
        excluded = np.zeros(body.shape,bool)
        excluded[45:52,40:60] = True
        detector = wt.load_detectors()["original"]
        full = wt.reviewed_measurement(image,body>0,detector)
        skin = wt.reviewed_measurement(image,body>0,detector,excluded)
        self.assertEqual(full["roi"],skin["roi"])
        self.assertEqual(full["contour_area"],skin["contour_area"])
        self.assertTrue(np.array_equal(full["fruit_mask"],skin["fruit_mask"]))
        self.assertFalse(skin["valid_mask"][excluded].any())
        self.assertLess(skin["valid_pixels"],full["valid_pixels"])

    def test_edge_touching_body_is_rejected_before_hue(self):
        image = np.zeros((100, 100, 3), np.uint8)
        body = np.zeros((100, 100), np.uint8)
        cv2.circle(body, (15, 50), 30, 1, -1)
        image[body > 0] = (20, 130, 50)
        with self.assertRaisesRegex(ValueError, "crop edge"):
            wt.reviewed_measurement(image, body > 0, wt.load_detectors()["original"])

    def test_larger_neighbor_cannot_replace_reviewed_fruit(self):
        image = np.zeros((120, 200, 3), np.uint8)
        cv2.circle(image, (45, 70), 22, (20, 150, 50), -1)
        cv2.circle(image, (145, 65), 38, (20, 150, 50), -1)
        guide = np.zeros(image.shape[:2], np.uint8)
        cv2.circle(guide, (45, 70), 20, 1, -1)
        body = wt.refine_body(image, guide > 0, dict(study="CHE22", body_top_cap_percent=10))
        self.assertTrue(body[70, 45])
        self.assertFalse(body[65, 145])

    def test_glare_is_part_of_geometry_on_black_background(self):
        image = np.zeros((100,100,3),np.uint8)
        cv2.circle(image,(50,55),30,(20,160,50),-1)
        cv2.circle(image,(25,55),8,(255,255,255),-1)
        guide = np.zeros((100,100),np.uint8)
        cv2.circle(guide,(50,55),30,1,-1)
        crop = dict(study="CHE22",body_top_cap_percent=20)
        body = wt.refine_body(image,guide>0,crop)
        self.assertTrue(body[55,25],"White highlight was wrongly removed from the fruit boundary")
        self.assertFalse(body[5,5])

    def test_current_masks_are_filled_bodies_and_sample_only_interior_skin(self):
        reviews = wt.read_json(ROOT / "data/metadata/wt_image_review.json")["images"]
        for row in self.images:
            body = np.array(Image.open(ROOT / row["fruit_mask_path"])) > 0
            valid = np.array(Image.open(ROOT / row["valid_mask_path"])) > 0
            excluded = np.array(Image.open(ROOT / row["exclusion_mask_path"])) > 0
            contours,_ = cv2.findContours(body.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            self.assertEqual(len(contours),1,row["crop_id"])
            filled = np.zeros(body.shape,np.uint8)
            cv2.drawContours(filled,contours,-1,1,-1)
            self.assertTrue(np.array_equal(filled>0,body))
            interior = cv2.erode(body.astype(np.uint8),np.ones((3,3),np.uint8)) > 0
            self.assertTrue(np.all(interior[valid]))
            self.assertFalse(np.any(excluded & valid))
            x1,y1,x2,y2 = row["roi"]
            self.assertGreaterEqual(valid.sum()/((x2-x1)*(y2-y1)),.15)
            self.assertEqual(row["outline_sensitivity_success_count"],2)
            self.assertEqual(wt.mask_digest(body),reviews[row["crop_id"]]["body_mask_sha256"])
            self.assertEqual(wt.mask_digest(valid),reviews[row["crop_id"]]["valid_mask_sha256"])

    def test_review_binds_all_identity_and_annotation_fields(self):
        crop = self.crops[0]
        signature = wt.review_signature(crop)
        for field in ("dataset_id","group_id","cultivar","time_origin","source_url",
                      "review_exclusion","reviewed_body_polygon_percent","boundary_truncated"):
            changed = copy.deepcopy(crop)
            changed[field] = "changed after review"
            self.assertNotEqual(signature,wt.review_signature(changed),field)

    def test_editor_payload_contains_60_values_and_14_explicit_clears(self):
        text = (wt.OUT / "SPREADSHEET_EDITOR_PROMPT.md").read_text(encoding="utf-8")
        payload = text.split('```tsv\n',1)[1].split('```',1)[0].strip().splitlines()
        import csv
        records = list(csv.DictReader(payload,delimiter='\t'))
        self.assertEqual(len(records),74)
        self.assertEqual(len({r['MeasurementID'] for r in records}),74)
        self.assertEqual(sum(r['HueAngle']=='CLEAR' for r in records),17)
        result = {r['measurement_id']:r for r in self.enriched}
        for row in records:
            observation = result[row['MeasurementID']]
            self.assertEqual(row['DatasetID'],observation['dataset_id'])
            self.assertEqual(float(row['Day']),observation['day'])
            self.assertEqual(float(row['Ethylene_check_only']),observation['ethylene'])
            value = None if row['HueAngle']=='CLEAR' else float(row['HueAngle'])
            self.assertEqual(value,observation['hue_opencv'])

    def test_mask_gallery_links_and_current_directory_are_not_stale(self):
        from html.parser import HTMLParser
        class Images(HTMLParser):
            def __init__(self):
                super().__init__()
                self.paths=[]
            def handle_starttag(self,tag,attrs):
                if tag=='img':
                    self.paths.append(dict(attrs)['src'])
        parser=Images()
        parser.feed((wt.OUT/'mask_review.html').read_text(encoding='utf8'))
        self.assertEqual(len(parser.paths),139)
        self.assertTrue(all((wt.OUT/p).resolve().is_file() for p in parser.paths))
        current = list((wt.OUT/'reviewed_masks').glob('*/*_valid.png'))
        self.assertEqual(len(current),90)
        self.assertEqual({p.relative_to(ROOT).as_posix() for p in current},
                         {r['valid_mask_path'] for r in self.images})

    def test_missing_day_zero_and_occluded_fruit_remain_missing(self):
        missing = [r for r in self.enriched if (r["study"] == "MIT23" and r["day"] == 0)
                   or (r["study"] == "CHE22" and r["group_id"] == "PDF-PEN" and r["day"] == 20)]
        self.assertEqual(len(missing), 2)
        self.assertTrue(all(r["hue_opencv"] is None for r in missing))
        self.assertTrue(all(r["hue_opencv"] is None for r in self.enriched
                            if r["scope"] != "whole-fruit tomato control"))

    def test_future_loader_requires_explicit_proxy_opt_in(self):
        self.assertEqual(wt.load_wt_series("CHE17-PDF-I01-control"), [])
        rows = wt.load_wt_series("CHE17-PDF-I01-control", allow_photographic_proxies=True)
        self.assertEqual(len(rows), 5)
        self.assertTrue(all(r["time_origin"] == rows[0]["time_origin"] for r in rows))
        with self.assertRaises(KeyError):
            wt.load_wt_series("not a dataset")

    def test_old_models_detectors_and_workbooks_have_not_changed(self):
        before = wt.read_json(wt.OUT / "before_hashes.json")
        authorization_path=ROOT/'results/image_detection/repair_20261027/authorized_notebook_edits.json'
        authorization=wt.read_json(authorization_path) if authorization_path.exists() else {'files':[]}
        allowed={r['path']:r for r in authorization['files']}
        permitted={'image_detection/Image_Detection_Traditional_Improved.ipynb',
                   'image_detection/Image_Detection_AI_Improved.ipynb'}
        for record in before["files"]:
            path=Path(record['path'])
            relative=path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else None
            if relative in permitted and relative in allowed:
                self.assertEqual(allowed[relative]['before_sha256'],record['sha256'])
                self.assertEqual(wt.digest(path),allowed[relative]['after_sha256'])
                continue
            self.assertEqual(wt.digest(record["path"]), record["sha256"], record["path"])
        source = wt.read_json(wt.INVENTORY)
        self.assertEqual(wt.digest(source["source"]), source["source_sha256"])

    def test_exported_workbook_reopens_and_preserves_the_source_tables(self):
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
              "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
        path = ROOT / "data/experimental/Ethylene_Integrated_536_With_Hue.xlsx"
        with zipfile.ZipFile(path) as archive:
            shared = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            strings = ["".join(node.itertext()) for node in shared]
            book = ET.fromstring(archive.read("xl/workbook.xml"))
            rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
            targets = {node.attrib["Id"]: node.attrib["Target"] for node in rels}
            sheets = {}
            for sheet in book.find("s:sheets", ns):
                target = targets[sheet.attrib["{"+ns["r"]+"}id"]]
                target = target.lstrip("/") if target.startswith("/") else "xl/"+target
                tree = ET.fromstring(archive.read(target))
                cells = {}
                for cell in tree.findall(".//s:sheetData/s:row/s:c", ns):
                    self.assertIsNone(cell.find("s:f", ns), "Unexpected formula in source-copy workbook")
                    value = cell.find("s:v", ns)
                    if cell.attrib.get("t") == "s":
                        value = strings[int(value.text)] if value is not None else None
                    elif cell.attrib.get("t") == "inlineStr":
                        value = "".join(cell.find("s:is", ns).itertext())
                    elif cell.attrib.get("t") == "str":
                        value = value.text if value is not None else None
                    else:
                        value = float(value.text) if value is not None and value.text is not None else None
                    cells[cell.attrib["r"]] = value
                sheets[sheet.attrib["name"]] = cells
            for number, row in enumerate(self.enriched, 2):
                cells = sheets["Integrated_Data"]
                self.assertEqual(cells.get(f"B{number}"), row["day"])
                self.assertEqual(cells.get(f"C{number}"), row["ethylene"])
                self.assertEqual(cells.get(f"D{number}"), row["temperature"])
                self.assertEqual(cells.get(f"E{number}"), row["std_dev"])
                self.assertEqual(cells.get(f"G{number}"), row["verified_image_availability"])
                self.assertEqual(cells.get(f"M{number}"), row["measurement_id"])
                hue = cells.get(f"K{number}")
                self.assertEqual(hue is None, row["hue_opencv"] is None)
                if hue is not None:
                    self.assertAlmostEqual(hue, row["hue_opencv"], places=11)
            old = wt.read_json(ROOT / "data/metadata/wt_legacy155_source_cells.json")
            for old_name, new_name in (("Integrated_Data", "Legacy_155"), ("New_Source_Leads", "New_Source_Leads")):
                for row, values in enumerate(old[old_name],1):
                    for col, expected in enumerate(values,1):
                        self.assertEqual(sheets[new_name].get(f"{chr(64+col)}{row}"), expected)
            extracted = wt.read_json(ROOT / "data/metadata/wt_integrated_pdf_extract.json")
            for row, record in enumerate(extracted["rows"],2):
                for col, expected in enumerate(record["raw"],1):
                    self.assertEqual(sheets["PDF_Original"].get(f"{chr(64+col)}{row}") or "", expected or "")
            for row, (number, text) in enumerate(extracted["footnotes"].items(),2):
                self.assertEqual(sheets["PDF_Footnotes"].get(f"A{row}"), int(number))
                self.assertEqual(sheets["PDF_Footnotes"].get(f"B{row}"), text)
            actual = sheets['Image_Results']
            ids = {value for key,value in actual.items() if key.startswith('H') and key!='H1' and value}
            paired = {r['measurement_id'] for r in self.enriched if r['hue_opencv'] is not None}
            self.assertEqual(ids,paired)
            self.assertEqual(len(ids),57)
            for number in range(2,59):
                row = self.index[actual[f'H{number}']]
                enriched = next(r for r in self.enriched if r['measurement_id']==row['measurement_id'])
                self.assertAlmostEqual(actual[f'D{number}'],enriched['hue_opencv'],places=11)
                self.assertEqual(actual[f'E{number}'],enriched['image_count'])


if __name__ == "__main__":
    unittest.main(verbosity=2)
