from pathlib import Path
from xml.sax.saxutils import escape
from PIL import ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

root = Path(__file__).resolve().parent
font_path = root/'dist/RawFeed-Regular.ttf'
font = TTFont(font_path)
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
rows = [(90,114,'RAWFeed.'),(24,224,'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
        (24,280,'abcdefghijklmnopqrstuvwxyz'),(32,350,'0123456789'),
        (29,414,'Ação · España · cœur · Straße · città'),
        (28,480,'ÀÁÂÃÄÅ Æ Ç Ø Œ Ř Š Ů Ž ñ œ ł'),
        (31,550,'£ € ¥ $ ¢ + − × ÷ = @ # & % { }')]
output = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="620" viewBox="0 0 900 620">',
          '<title>RawFeed Regular · William C. Canin</title>',
          '<rect width="900" height="620" fill="#f3f0eb"/>']
for size,y,line in rows:
    measure=ImageFont.truetype(str(font_path),size)
    output.append(f'<g aria-label="{escape(line)}" fill="#20201e">')
    for i,char in enumerate(line):
        x=36+measure.getlength(line[:i+1])-measure.getlength(char)
        pen=SVGPathPen(glyphs)
        glyphs[cmap[ord(char)]].draw(pen)
        path=pen.getCommands()
        if path:
            color=' fill="#a64034"' if char=='.' else ''
            output.append(f'<path{color} transform="translate({x} {y}) scale({size/1000} {-size/1000})" d="{path}"/>')
    output.append('</g>')
(root/'specimen.svg').write_text('\n'.join(output+['</svg>'])+'\n')
