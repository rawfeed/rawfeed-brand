"""Validate coverage, shaping, deterministic output and wordmark fidelity."""
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

root=Path(__file__).resolve().parent
dist=root/'dist'
ttf=dist/'RawFeed-Regular.ttf'
files=sorted(dist.glob('RawFeed-Regular.*'))
assert len(files)==4
hashes={path:hashlib.sha256(path.read_bytes()).hexdigest() for path in files}
subprocess.run([sys.executable,'build.py','--from-ufo'],cwd=root,check=True)
assert hashes=={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}

points=set(range(32,127))|set(range(160,384))|set(map(ord,'€−×÷–—‘’“”…'))
with TemporaryDirectory() as tmp:
    compressed=Path(tmp)/'RawFeed-Regular.woff2'
    compressed.write_bytes((dist/compressed.name).read_bytes())
    subprocess.run(['woff2_decompress',str(compressed)],check=True)
    for path in [p for p in files if p.suffix!='.woff2']+[compressed.with_suffix('.ttf')]:
        font=TTFont(path,checkChecksums=2)
        font.ensureDecompiled()
        assert points<=font.getBestCmap().keys(),path.name
        assert font['head'].unitsPerEm==1000
        assert {record.FeatureTag for record in font['GPOS'].table.FeatureList.FeatureRecord}>={'kern','mark'}
        assert {record.FeatureTag for record in font['GSUB'].table.FeatureList.FeatureRecord}=={'dlig'}
        assert ('CFF ' if path.suffix=='.otf' else 'glyf') in font
        print(path.name,'tables and coverage verified')

measure=ImageFont.truetype(str(ttf),100)
assert measure.getlength('RF',features=['dlig'])<measure.getlength('RF')
for text in ['Ação','English','España','cœur','Straße','città']:
    import unicodedata
    assert bytes(measure.getmask(text))==bytes(measure.getmask(unicodedata.normalize('NFD',text)))

ref=np.array(Image.open(root/'references/Wordmark-RAWFeed.png').convert('RGB')).max(axis=2)<128
proof=Image.new('L',(2172,724))
font=ImageFont.truetype(str(ttf),1000/2.6)
ImageDraw.Draw(proof).text((148.6,537),'RAWFeed.',font=font,anchor='ls',fill=255)
mask=np.array(proof)>127
mask[:,1950:]=False
score=(mask&ref).sum()/(mask|ref).sum()
assert score>=.97,score
print(f'Wordmark IoU without period: {score:.2%}')
