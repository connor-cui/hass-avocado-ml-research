"""Fetch authentic LVIS/COCO evaluation assets and their independent annotations."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/images/detector_benchmark_20261027'
OUT=ROOT/'results/image_detection/repair_20261027'
INDEX_URL='https://dl.fbaipublicfiles.com/LVIS/lvis_v1_val.json.zip'

def download(url,path,limit=256*1024*1024):
    if path.exists():
        return
    if not url.startswith('https://'):
        raise ValueError('Only HTTPS public-source assets are supported.')
    path.parent.mkdir(parents=True,exist_ok=True)
    request=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 scientific-image-evaluation'})
    with urllib.request.urlopen(request,timeout=60) as response:
        payload=response.read(limit+1)
    if len(payload)>limit:
        raise ValueError('Asset exceeds the bounded download size.')
    with path.open('xb') as stream:
        stream.write(payload)
    print('Downloaded',path.name,len(payload),flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index-only',action='store_true')
    parser.add_argument('--max-images',type=int,default=50)
    parser.add_argument('--orchard',action='store_true')
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.orchard:
        records=[]
        for name,species,url,author,license_name in [
            ('Green_Tomatoes.jpg','tomato','https://upload.wikimedia.org/wikipedia/commons/1/19/Green_Tomatoes.jpg','TigerisLagoona','CC BY-SA3.0'),
            ('Tomatoes_1400x1050.jpg','tomato','https://upload.wikimedia.org/wikipedia/commons/6/63/Tomatoes_1400x1050.jpg','Noak Westerberg','Public domain'),
            ('Avocado_fruitnfoliage.jpg','avocado','https://upload.wikimedia.org/wikipedia/commons/a/ac/Avocado_fruitnfoliage.jpg','Geographer','CC BY1.0'),
            ('Avocado_On_Tree.jpg','avocado','https://upload.wikimedia.org/wikipedia/commons/5/5d/Avocado_On_Tree.jpg','Safari Travel Plus','CC0')]:
            path=DATA/'originals'/name
            download(url,path,30*1024*1024)
            records.append(dict(path=path.relative_to(ROOT).as_posix(),url=url,
                source_page='https://commons.wikimedia.org/wiki/File:'+name,species=species,
                author=author,license=license_name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        (OUT/'orchard_sources.json').write_text(json.dumps(dict(images=records),indent=2),encoding='utf8')
        return
    cache=ROOT/'tmp/detector_benchmark_20261027'
    archive=cache/'lvis_v1_val.json.zip'
    download(INDEX_URL,archive)
    with zipfile.ZipFile(archive) as opened:
        name=next(n for n in opened.namelist() if n.endswith('.json'))
        dataset=json.loads(opened.read(name))
    categories={c['id']:c['name'] for c in dataset['categories'] if c['name'] in ('tomato','avocado')}
    annotations=[a for a in dataset['annotations'] if a['category_id'] in categories]
    images={i['id']:i for i in dataset['images']}
    print('Category IDs',categories,'instances',len(annotations),'photographs',len({a['image_id'] for a in annotations}),flush=True)
    # Preserve all target instances in the selected dataset, not only easy masks.
    payload=dict(source=INDEX_URL,annotation_archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
        dataset_info=dataset.get('info'),annotation_license=dataset.get('licenses'),categories=categories,
        images=[images[i] for i in sorted({a['image_id'] for a in annotations})],annotations=annotations)
    (OUT/'lvis_fruit_inventory.json').write_text(json.dumps(payload,indent=2),encoding='utf8')
    if args.index_only:
        return
    chosen=set()
    for category in categories:
        ids={a['image_id'] for a in annotations if a['category_id']==category}
        ordered=sorted(ids,key=lambda i:hashlib.sha256(f'fruit-benchmark-v1-{i}'.encode()).hexdigest())
        chosen.update(ordered[:args.max_images//2])
    selected=[i for i in payload['images'] if i['id'] in chosen]
    (OUT/'selection_before_inference.json').write_text(json.dumps(dict(
        rule='Fixed hash ordering, up to25 distinct photos per species; selected before inference. All265 source photos and2259 annotations retained in inventory.',
        images=[i['id'] for i in selected]),indent=2),encoding='utf8')
    def fetch(image):
        url=image['coco_url'].replace('http://images.cocodataset.org/',
            'https://s3.amazonaws.com/images.cocodataset.org/')
        path=DATA/'originals'/Path(url).name
        download(url,path,20*1024*1024)
        return dict(image_id=image['id'],url=url,path=path.relative_to(ROOT).as_posix(),
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(),width=image['width'],height=image['height'])
    with ThreadPoolExecutor(max_workers=4) as executor:
        records=list(executor.map(fetch,selected))
    (OUT/'image_sources.json').write_text(json.dumps(dict(images=records),indent=2),encoding='utf8')

if __name__=='__main__':
    main()
