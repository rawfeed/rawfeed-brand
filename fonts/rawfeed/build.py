#!/usr/bin/env python3
from pathlib import Path
import json
import re
import subprocess
import sys
from xml.sax.saxutils import escape

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
OUTLINES = ROOT / 'source' / 'outlines.json'
DESIGN = ROOT / 'source' / 'design.json'
EPOCH = 3786912000


def source_wordmark():
    html = (ROOT / 'references/rawfeed-animation.html').read_text()
    geometries = {}
    raw = {}
    origins = {}
    for css, char, png_y in zip(
        ('r', 'a', 'w', 'f', 'ee1', 'd'), 'RAWFed', (277, 288, 287, 191, 357, 271)
    ):
        box, path = re.search(
            rf'<svg class="{css}" viewBox="([^"]+)"><path [^>]*?d="([^"]+)"', html
        ).groups()
        x, y, width, height = map(int, box.split())
        pen = RecordingPen()
        parse_path(path, pen)
        contours = []
        for operation, points in pen.value:
            if operation == 'moveTo':
                contours.append([])
            if operation in ('moveTo', 'lineTo'):
                contours[-1].append(points[0])
        top = min(py for contour in contours for _, py in contour)
        raw[char] = [[(px-x, y+height-py) for px, py in c] for c in contours]
        geometries[char] = [[
            (round((px-x)*2.756), round((537-png_y-(py-top)*1.06)*2.6))
            for px, py in c
        ] for c in contours]
        origins[char] = width
    geometries['.'] = [[(0,0),(0,151),(151,151),(151,0)]]
    return geometries, raw


def union_polygons(polygons, scale=1):
    """Flatten overlapping contours, retaining counters in the resulting polygons."""
    from ctypes import CDLL, c_char_p, c_int, c_void_p, string_at
    from ctypes.util import find_library
    lib = CDLL(find_library('geos_c'))
    lib.initGEOS.argtypes = [c_void_p, c_void_p]
    lib.initGEOS(None, None)
    bindings = {
        'GEOSWKTReader_create': ([], c_void_p),
        'GEOSWKTReader_read': ([c_void_p,c_char_p], c_void_p),
        'GEOSUnaryUnion': ([c_void_p], c_void_p),
        'GEOSWKTWriter_create': ([], c_void_p),
        'GEOSWKTWriter_setRoundingPrecision': ([c_void_p,c_int], None),
        'GEOSWKTWriter_write': ([c_void_p,c_void_p], c_void_p),
        'GEOSFree': ([c_void_p], None),
        'GEOSGeom_destroy': ([c_void_p], None),
        'GEOSWKTReader_destroy': ([c_void_p], None),
        'GEOSWKTWriter_destroy': ([c_void_p], None),
    }
    for name,(args,result) in bindings.items():
        method=getattr(lib,name)
        method.argtypes=args
        method.restype=result
    def ring(contour):
        return '('+','.join(f'{x} {y}' for x,y in [*contour,contour[0]])+')'
    polygons = ['('+','.join(ring(contour) for contour in polygon)+')' for polygon in polygons]
    rdr=lib.GEOSWKTReader_create()
    wrt=lib.GEOSWKTWriter_create()
    lib.GEOSWKTWriter_setRoundingPrecision(wrt,6)
    geom=lib.GEOSWKTReader_read(rdr, ('MULTIPOLYGON ('+','.join(polygons)+')').encode())
    merged=lib.GEOSUnaryUnion(geom)
    buffer=lib.GEOSWKTWriter_write(wrt,merged)
    result=string_at(buffer).decode()
    lib.GEOSFree(buffer)
    lib.GEOSGeom_destroy(merged)
    lib.GEOSGeom_destroy(geom)
    lib.GEOSWKTWriter_destroy(wrt)
    lib.GEOSWKTReader_destroy(rdr)
    output=[]
    for polygon in result.strip().removeprefix('MULTIPOLYGON ').removeprefix('POLYGON ').strip(' ').split(')), (('):
        for index, ring_text in enumerate(re.split(r'\), \(',polygon.strip('()'))):
            coords=[tuple(round(float(n)*scale) for n in pair.split()) for pair in ring_text.strip('()').split(',')]
            contour=coords[:-1]
            area=sum(x*v-y*u for (x,y),(u,v) in zip(contour,contour[1:]+contour[:1]))
            output.append(contour if (area>0)==(index>0) else contour[::-1])
    return output


def glyph_name(c):
    return f'uni{ord(c):04X}'


def compile_font(outlines, cmap, features, target, truetype):
    names = ['.notdef', *sorted(set(outlines)-{'.notdef'})]
    fb = FontBuilder(1000, isTTF=truetype)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    metrics = {}
    glyphs = {}
    for name in names:
        item = outlines[name]
        metrics[name] = (item['advance'], min((x for c in item['contours'] for x,_ in c),default=0))
        pen = TTGlyphPen(None) if truetype else T2CharStringPen(item['advance'],None)
        for contour in item['contours']:
            pen.moveTo(tuple(contour[0]))
            for point in contour[1:]:
                pen.lineTo(tuple(point))
            pen.closePath()
        glyphs[name] = pen.glyph() if truetype else pen.getCharString()
    if truetype:
        fb.setupGlyf(glyphs)
    else:
        fb.setupCFF('RawFeed-Regular', {'FullName':'RawFeed Regular','FamilyName':'RawFeed','Weight':'Regular'}, glyphs, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1170, descent=-300)
    fb.setupNameTable({'familyName':'RawFeed','styleName':'Regular','uniqueFontIdentifier':'RawFeed-Regular-1.000',
        'fullName':'RawFeed Regular','psName':'RawFeed-Regular','version':'Version 1.000',
        'designer':'William C. Canin','manufacturer':'RawFeed','vendorURL':'https://rawfeed.github.io/'})
    fb.setupOS2(version=4,sTypoAscender=1170,sTypoDescender=-300,usWinAscent=1170,usWinDescent=300,
        sxHeight=463,sCapHeight=676,usWeightClass=400,fsSelection=192,achVendID='RAWF',fsType=0)
    fb.setupPost()
    fb.setupHead(created=EPOCH,modified=EPOCH)
    fb.font.recalcTimestamp=False
    fb.addOpenTypeFeatures(features)
    fb.save(target)
    return fb.font


def setup(proof=False):
    config=json.loads(DESIGN.read_text())
    source, raw = source_wordmark()
    source['RF.liga']=union_polygons([raw['R'], *[[[(x+195,y) for x,y in c]] for c in raw['F']]], 2.756)
    glyphs={'.notdef': {'advance':420,'contours':[[(45,0),(45,620),(375,620),(375,0)],[(95,50),(325,50),(325,570),(95,570)]]}}
    for char, contours in source.items():
        name='RF.liga' if len(char)>1 else glyph_name(char)
        glyphs[name]={'advance':max(x for c in contours for x,_ in c)+80,
            'contours': [[(x+40,y) for x,y in c] for c in contours]}
    cmap={ord(c):glyph_name(c) for c in source if len(c)==1}
    if not proof:
        all_outlines=json.loads(OUTLINES.read_text())
        glyphs.update(all_outlines['glyphs'])
        cmap.update({int(k):v for k,v in all_outlines['cmap'].items()})
    kern=[]
    order='RAWFeed.'
    positions=config['wordmark_x']
    for i,(a,b) in enumerate(zip(order,order[1:])):
        first,second=map(glyph_name,(a,b))
        advance=positions[i+1]-positions[i]
        kern.append(f'pos {first} {second} {advance-glyphs[first]["advance"]};')
    if not proof:
        for pair, adjustment in config['text_kerning'].items():
            first,second=map(glyph_name,pair)
            kern.append(f'pos {first} {second} {adjustment};')
    kern.append(f'pos RF.liga {glyph_name(".")} {1047-glyphs["RF.liga"]["advance"]};')
    features='languagesystem DFLT dflt; languagesystem latn dflt;\n'
    features+='feature kern {\n'+'\n'.join(kern)+'\n} kern;\n'
    features+=f'feature dlig {{ sub {glyph_name("R")} {glyph_name("F")} by RF.liga; }} dlig;\n'
    if not proof:
        features+=(ROOT/'source/marks.fea').read_text()
    return glyphs,cmap,features


def export_sources(glyphs, cmap, features, write_master):
    from fontTools.ufoLib import UFOWriter
    from types import SimpleNamespace
    directory=ROOT/'source/RawFeed-Regular.ufo'
    SVG=ROOT/'glyphs'
    SVG.mkdir(exist_ok=True)
    if write_master:
        with UFOWriter(directory,formatVersion=3) as writer:
            writer.writeInfo(SimpleNamespace(familyName='RawFeed',styleName='Regular',unitsPerEm=1000,
                ascender=1170,descender=-300,xHeight=463,capHeight=676,openTypeNameDesigner='William C. Canin',
                openTypeNameManufacturer='RawFeed',openTypeNameManufacturerURL='https://rawfeed.github.io/'))
            writer.writeFeatures(features)
            glyphset=writer.getGlyphSet()
            for name,item in sorted(glyphs.items()):
                def draw(pen):
                    for contour in item['contours']:
                        pen.beginPath()
                        for point in contour:
                            pen.addPoint(point,segmentType='line')
                        pen.endPath()
                glyphset.writeGlyph(name,SimpleNamespace(width=item['advance'],
                    unicodes=[cp for cp,gn in cmap.items() if gn==name]),draw)
            glyphset.writeContents()
            writer.writeLayerContents()
    for name,item in sorted(glyphs.items()):
        paths=' '.join('M'+'L'.join(f'{x} {-y}' for x,y in c)+'Z' for c in item['contours'])
        (SVG/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -1170 {max(1,item["advance"])} 1470"><title>{escape(name)}</title><path d="{paths}"/></svg>\n')


def load_ufo():
    from types import SimpleNamespace
    from fontTools.ufoLib import UFOReader
    from fontTools.pens.pointPen import PointToSegmentPen
    with UFOReader(ROOT/'source/RawFeed-Regular.ufo') as reader:
        glyphset=reader.getGlyphSet()
        glyphs={}
        cmap={}
        for name in sorted(glyphset.keys()):
            info=SimpleNamespace(unicodes=[],width=0)
            pen=RecordingPen()
            glyphset.readGlyph(name,info,PointToSegmentPen(pen))
            contours=[]
            for operation,points in pen.value:
                if operation=='moveTo':
                    contours.append([])
                if operation in ('moveTo','lineTo'):
                    contours[-1].append(points[0])
                elif operation not in ('closePath','endPath'):
                    raise ValueError(f'{name}: only closed straight contours are supported')
            glyphs[name]={'advance':info.width,'contours':contours}
            cmap.update({cp:name for cp in info.unicodes})
        return glyphs,cmap,reader.readFeatures()


def main():
    proof='--proof' in sys.argv
    glyphs,cmap,features=load_ufo() if "--from-ufo" in sys.argv else setup(proof)
    target=Path('/tmp/RawFeed-Proof.ttf') if proof else DIST/'RawFeed-Regular.ttf'
    font=compile_font(glyphs,cmap,features,target,True)
    if proof:
        return
    compile_font(glyphs,cmap,features,DIST/'RawFeed-Regular.otf',False)
    font.flavor='woff'
    font.save(DIST/'RawFeed-Regular.woff')
    subprocess.run(['woff2_compress',str(target)],check=True)
    export_sources(glyphs,cmap,features, "--from-ufo" not in sys.argv)


if __name__=='__main__':
    main()
