"""Focused notebook/API regressions; references never come from detector predictions."""
import ast
import hashlib
import json
from pathlib import Path
import unittest
import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/image_detection/repair_20261027'

def definitions(kind,before=False):
    filename=f'Image_Detection_{"Traditional" if kind=="traditional" else "AI"}_Improved.ipynb'
    path=(OUT/'before/image_detection'/filename) if before else (ROOT/'image_detection'/filename)
    cell=next(c for c in json.loads(path.read_text(encoding='utf8'))['cells'] if c['cell_type']=='code')
    namespace={}
    exec(compile(''.join(cell['source']),str(path),'exec'),namespace)
    return namespace

def fruit_pair(clipped=False,touching=False):
    image=np.full((240,360,3),(180,70,25),np.uint8)
    mask=np.zeros(image.shape[:2],np.uint8)
    center=(7,130) if clipped else (100,130)
    cv2.ellipse(mask,center,(43,65),0,0,360,1,-1)
    image[mask>0]=(25,75,210)
    if touching:
        cv2.ellipse(image,(175,130),(43,65),0,0,360,(25,75,210),-1)
    return image,mask>0

class DetectorRepairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.methods={k:definitions(k) for k in ('traditional','ai')}

    def test_unchanged_original(self):
        baseline=json.loads((OUT/'baseline.json').read_text())
        self.assertEqual(hashlib.sha256((ROOT/'image_detection/Image_Detection_Final.ipynb').read_bytes()).hexdigest(),baseline['original_sha256'])

    def test_invalid_inputs_and_periodic_hue(self):
        for kind,ns in self.methods.items():
            self.assertAlmostEqual(ns['circular_hue_mean']([179,1]),0,places=10)
            for values in ([0,90],[],[180],[True],[1+2j]):
                with self.assertRaises(ValueError,msg=(kind,values)):
                    ns['circular_hue_mean'](values)
            for image in (np.zeros((0,0,3),np.uint8),np.zeros((20,20,3),float)):
                with self.assertRaises(ValueError):ns['measure_hue'](image)

    def test_explicit_clipped_source_is_rejected_before_inference(self):
        image,_=fruit_pair(clipped=True)
        for ns in self.methods.values():
            with self.assertRaisesRegex(ValueError,'clipped|occluded'):
                ns['measure_hue'](image,target_point=(10,130),source_complete=False)

    def test_one_edge_contact_cannot_pass_component_selection(self):
        mask=np.zeros((100,100),np.uint8)
        cv2.circle(mask,(5,50),25,1,-1)
        for ns in self.methods.values():
            with self.assertRaisesRegex(ValueError,'boundary'):
                ns['select_component'](mask,(10.,50.))

    def test_clipped_photo_rejected_without_manual_completeness_hint(self):
        image,_=fruit_pair(clipped=True)
        for ns in self.methods.values():
            with self.assertRaises(ValueError):
                ns['measure_hue'](image,target_point=(10,130),target_box=(0,40,80,220))

    def test_target_identity_is_independent_of_contour_order_and_size(self):
        mask=np.zeros((200,400),np.uint8)
        cv2.ellipse(mask,(80,110),(20,60),0,0,360,1,-1)
        cv2.circle(mask,(290,100),75,1,-1)
        for ns in self.methods.values():
            selected,_=ns['select_component'](mask,(80.,110.))
            self.assertTrue(selected[110,80]);self.assertFalse(selected[100,290])
            self.assertGreater(np.count_nonzero(selected),3000)

    def test_context_keeps_original_coordinates_and_requires_identity(self):
        image,_=fruit_pair()
        for ns in self.methods.values():
            with self.assertRaises(ValueError):ns['_context'](image,None,(30,30,180,220),None)
            crop,point,box=ns['_context'](image,(100,130),(30,30,180,220),None)
            self.assertEqual(point,(70.,100.));self.assertEqual(box,(30,30,180,220))
            np.testing.assert_array_equal(crop,image[30:220,30:180])

    def test_two_separate_fruit_need_target_and_touching_fruit_abstain(self):
        first=np.zeros((180,300),np.uint8)
        cv2.circle(first,(70,90),35,1,-1);cv2.circle(first,(230,90),35,1,-1)
        touching=np.zeros_like(first)
        cv2.circle(touching,(90,90),40,1,-1);cv2.circle(touching,(160,90),40,1,-1)
        for ns in self.methods.values():
            with self.assertRaises(ValueError):ns['select_component'](first)
            mask,_=ns['select_component'](first,(70.,90.))
            self.assertTrue(mask[90,70]);self.assertFalse(mask[90,230])
            with self.assertRaises(ValueError):ns['select_component'](touching,(90.,90.))

    def test_exclusions_do_not_move_geometry_and_original_pixels_are_used(self):
        image,body=fruit_pair()
        excluded=np.zeros(body.shape,bool);excluded[120:130,90:110]=True
        for ns in self.methods.values():
            one=ns['_measure_body'](image,body,np.zeros_like(body),3.5,.1,96)
            two=ns['_measure_body'](image,body,excluded,3.5,.1,96)
            self.assertEqual(one['roi'],two['roi']);self.assertEqual(one['contour_area'],two['contour_area'])
            self.assertFalse(two['valid_mask'][excluded].any())
            hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
            self.assertAlmostEqual(two['hue_opencv'],ns['circular_hue_mean'](hsv[:,:,0][two['valid_mask']]),places=12)

    def test_reference_preprocessing_is_exact(self):
        from PIL import Image
        image,_=fruit_pair()
        resized=np.asarray(Image.fromarray(cv2.cvtColor(image,cv2.COLOR_BGR2RGB)).resize((320,320),Image.Resampling.LANCZOS))
        reference=resized.astype(float)/resized.max()
        for i,(mean,sd) in enumerate(zip([.485,.456,.406],[.229,.224,.225])):
            reference[:,:,i]=(reference[:,:,i]-mean)/sd
        np.testing.assert_array_equal(self.methods['ai']['preprocess'](image),reference.transpose(2,0,1)[None].astype(np.float32))

    def test_model_cache_identity_and_bad_weight_files(self):
        ns=self.methods['ai']
        first=ns['get_network']()
        self.assertIs(first,ns['get_network']())
        with self.assertRaises(FileNotFoundError):ns['get_network'](OUT/'missing.onnx')
        with self.assertRaisesRegex(ValueError,'checksum'):ns['get_network'](expected_sha256='0'*64)
        import tempfile,shutil
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as directory:
            other=Path(directory)/'same-verified-weights.onnx'
            shutil.copyfile(ns['MODEL_PATH'],other)
            second=ns['get_network'](other)
            self.assertIsNot(first,second)
            self.assertIs(second,ns['get_network'](other))

    def test_glare_and_too_few_skin_pixels(self):
        image,body=fruit_pair()
        cv2.circle(image,(65,95),8,(255,255,255),-1)
        for ns in self.methods.values():
            result=ns['_measure_body'](image,body,np.zeros_like(body),3.5,.1,96)
            hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
            self.assertFalse(result['valid_mask'][hsv[:,:,1]<=40].any())
            self.assertLess(abs(result['hue_opencv']-ns['circular_hue_mean'](hsv[:,:,0][result['valid_mask']])),1e-10)
            with self.assertRaises(ValueError):
                ns['_measure_body'](image,body,np.ones_like(body),3.5,.1,96)
        import tempfile,shutil
        with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as directory:
            other=Path(directory)/'same-verified-weights.onnx'
            shutil.copyfile(ns['MODEL_PATH'],other)
            second=ns['get_network'](other)
            self.assertIsNot(first,second)
            self.assertIs(second,ns['get_network'](other))

    def test_glare_and_too_few_skin_pixels(self):
        image,body=fruit_pair()
        cv2.circle(image,(65,95),8,(255,255,255),-1)
        for ns in self.methods.values():
            result=ns['_measure_body'](image,body,np.zeros_like(body),3.5,.1,96)
            hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
            self.assertFalse(result['valid_mask'][hsv[:,:,1]<=40].any())
            self.assertLess(abs(result['hue_opencv']-ns['circular_hue_mean'](hsv[:,:,0][result['valid_mask']])),1e-10)
            with self.assertRaises(ValueError):
                ns['_measure_body'](image,body,np.ones_like(body),3.5,.1,96)

    def test_actual_assisted_inference_and_compatibility(self):
        image,truth=fruit_pair()
        original=image.copy()
        for kind,ns in self.methods.items():
            result=ns['measure_hue'](image,3.5,.1,96,target_point=(100,130),target_box=(35,45,165,215),return_masks=True)
            self.assertEqual(result['hue'],2*result['hue_opencv'])
            self.assertEqual(result['boundary_variants_measurable'],2)
            self.assertLess(result['boundary_sensitivity_max_H'],1)
            self.assertTrue(np.array_equal(image,original))
            iou=np.count_nonzero(result['body_mask']&truth)/np.count_nonzero(result['body_mask']|truth)
            self.assertGreater(iou,.80,(kind,iou))
            repeated=ns['measure_hue'](image,3.5,.1,96,target_point=(100,130),target_box=(35,45,165,215),return_masks=True)
            self.assertEqual(result['measurement_signature'],repeated['measurement_signature'])
            shifted=ns['measure_hue'](image,3.5,.11,96,target_point=(100,130),target_box=(35,45,165,215),return_masks=True)
            self.assertNotEqual(result['measurement_signature'],shifted['measurement_signature'])
            if kind=='ai':
                self.assertGreater(result['segmentation_diagnostics']['raw_saliency_max'],.1)

if __name__=='__main__':unittest.main(verbosity=2)
