"""personal photos stay outside git: prep_photos.py <uploads dir> <out dir> (upright, max 2048 px, otherwise untouched)"""
import sys, os
from PIL import Image, ImageOps
N = dict(hug='b2d620e3', cake='d4a0b990', salon='6b7b761f', hands='a3182c27', pizza='eb8eed70', queue='d5f09a1f', dance='27946aa4', kayak='70a2d24c', saree='c0d1b214', roses='bc7c00d2', wedding='40ad8eb7', ropes='56b7424b', wheel='d91913a3', daisies='121e9914', lamp='c0d12b8b', deodar='d7d3bb03', escalator='916f54f9', lights='e9bec105', snow='26f5aa42', snowselfie='97bd2821', rabbit='1ce687a7', lift='c5c0a80f', icecream='7946e19e', temple='b89c7be7')
for k, v in N.items():
    f = [x for x in os.listdir(sys.argv[1]) if x.startswith(v)][0]; i = ImageOps.exif_transpose(Image.open(os.path.join(sys.argv[1], f))).convert('RGB'); i.thumbnail((2048, 2048), Image.LANCZOS); i.save(f'{sys.argv[2]}/{k}.jpg', quality=95); print(k, i.size)
