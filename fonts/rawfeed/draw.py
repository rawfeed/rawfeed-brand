"""Generate the editable contour data for the characters outside the wordmark."""
import json
import unicodedata as ud
from build import ROOT, glyph_name, source_wordmark, union_polygons

def wind(points, hole=False):
    area=sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))
    return points if (area>0)==hole else points[::-1]

drawing={}
for line in (ROOT/'source/drawing.txt').read_text().splitlines():
    if not line or line.startswith('## '):
        continue
    char, shapes=line.split(' ',1)
    drawing[char]=[]
    for shape in shapes.split('|'):
        hole=shape.startswith('!')
        drawing[char].append(wind([tuple(map(int,p.split(','))) for p in shape.lstrip('!').split()],hole))

def box(x,y,w,h):
    return [(x,y),(x,y+h),(x+w,y+h),(x+w,y)]

def width(cs):
    return max((x for c in cs for x,_ in c),default=0)

def top(cs):
    return max((y for c in cs for _,y in c),default=0)

def move(cs, dx=0, dy=0, sx=1, sy=1):
    result=[]
    for c in cs:
        path=[(round(dx+x*sx),round(dy+y*sy)) for x,y in c]
        result.append(path if sx*sy>0 else path[::-1])
    return result

def reflect(source,target):
    drawing[target]=move(drawing[source],dx=width(drawing[source]),sx=-1)

for a,b in zip('([{</',' )]}>\\'.strip()):
    reflect(a,b)

drawing[' ']=[]
drawing['\xa0']=[]
drawing['\xad']=drawing['-']
drawing['ı']=drawing['i'][:1]
drawing['ȷ']=drawing['j'][:1]
drawing['·']=move([box(0,0,151,151)],dy=218)
drawing['–']=move(drawing['-'],sx=1.4)
drawing['—']=move(drawing['-'],sx=2)
drawing['−']=drawing['-']
drawing['±']=drawing['+']+[box(0,-92,424,104)]
drawing['×']=move(drawing['x'],dy=61)
drawing['÷']=[box(0,240,432,105),box(147,405,138,138),box(147,42,138,138)]
drawing['°']=move(drawing['o'],dy=442,sx=.5,sy=.5)
drawing['†']=move(drawing['+'],dy=180)+[box(152,0,120,255)]
drawing['•']=move([box(0,0,190,190)],dy=210)
drawing['…']=[box(x,0,151,151) for x in (0,212,424)]
for source,target in [("'",'’'),('"','”')]:
    drawing[target]=drawing[source]
    drawing[chr(ord(target)-1)]=move(drawing[source],dy=1158,sy=-1)
drawing['«']=move(drawing['<'],sx=.55)+move(drawing['<'],dx=190,sx=.55)
reflect('«','»')
drawing['‹']=move(drawing['<'],sx=.55)
reflect('‹','›')
drawing['¿']=move(drawing['?'],dx=467,dy=510,sx=-1,sy=-1)
drawing['¡']=move(drawing['!'],dx=158,dy=463,sx=-1,sy=-1)
drawing['¢']=drawing['c']+[box(185,463,100,114),box(185,-124,100,124)]
drawing['£']=[wind([(0,0),(0,148),(84,148),(84,274),(10,274),(10,406),(84,406),(84,561),(197,676),(513,676),(513,517),(261,517),(261,406),(440,406),(440,274),(261,274),(261,148),(535,148),(535,0)])]
drawing['¤']=move(drawing['o'],dy=94)+[box(186,557,138,100),box(186,-6,138,100)]
drawing['¥']=drawing['Y']+[box(73,104,474,105)]
drawing['€']=drawing['C']+[box(181,233,219,84),box(181,360,260,84)]
drawing['§']=move(drawing['S'],dy=205,sy=.78)+[box(30,-120,415,95),box(398,-25,146,95)]
drawing['¶']=[wind([(0,430),(0,562),(119,676),(563,676),(563,530),(508,530),(508,0),(384,0),(384,530),(319,530),(319,0),(184,0),(184,330),(100,330)])]
drawing['©']=move(drawing['O'],sx=1.16)+move(drawing['C'],dx=222,dy=220,sx=.45,sy=.35)
drawing['®']=move(drawing['O'],sx=1.16)+move(source_wordmark()[0]['R'],dx=221,dy=225,sx=.33,sy=.34)
drawing['™']=move(drawing['T'],dy=370,sx=.48,sy=.45)+move(drawing['M'],dx=317,dy=370,sx=.48,sy=.45)
drawing['¬']=[wind([(0,244),(0,360),(422,360),(422,103),(308,103),(308,244)])]
drawing['¦']=[box(0,386,115,354),box(0,-133,115,349)]
drawing['µ']=drawing['u']+[box(0,-165,165,165)]
drawing['ª']=move(drawing['a'],dy=410,sx=.58,sy=.57)
drawing['º']=move(drawing['o'],dy=410,sx=.58,sy=.57)
for digit, char in [('1','¹'),('2','²'),('3','³')]:
    drawing[char]=move(drawing[digit],dy=376,sx=.49,sy=.48)
for char, num, den in [('¼','1','4'),('½','1','2'),('¾','3','4')]:
    drawing[char]=move(drawing[num],dy=341,sx=.42,sy=.49)+move(drawing['/'],dx=206,sx=.70)+move(drawing[den],dx=516,sx=.42,sy=.49)

base_source=source_wordmark()[0]
base={**drawing,**base_source}
drawing['Æ']=move(base['A'],sx=.91)+move(base['E'],dx=595,sx=.79)
drawing['æ']=move(base['a'],sx=.90)+move(base['e'],dx=466,sx=.90)
drawing['Œ']=move(base['O'],sx=.90)+move(base['E'],dx=540,sx=.84)
drawing['œ']=move(base['o'],sx=.90)+move(base['e'],dx=466,sx=.90)
drawing['Ø']=base['O']+move(drawing['/'],dx=61)
drawing['ø']=base['o']+move(drawing['/'],dx=37,dy=3,sx=.82,sy=.68)
drawing['Ð']=base['D']+[box(-90,275,265,110)]
drawing['ð']=base['o']+[wind([(128,463),(243,630),(161,708),(284,744),(355,679),(426,724),(505,656),(439,604),(505,463)])]
drawing['Þ']=move(base['P'],dy=-177,sy=.94)+[box(0,450,169,226)]
drawing['þ']=base['p']+[box(0,463,165,265)]
drawing['ß']=[wind([(0,0),(0,611),(116,728),(398,728),(504,621),(504,500),(426,429),(523,341),(523,110),(407,0),(218,0),(218,139),(358,139),(358,314),(207,314),(207,459),(339,459),(339,584),(165,584),(165,0)])]
drawing['Đ']=drawing['Ð']
drawing['đ']=base['d']+[box(160,525,405,98)]
drawing['Ħ']=base['H']+[box(180,526,238,83)]
drawing['ħ']=base['h']+[box(-57,541,318,88)]
drawing['Ł']=base['L']+[wind([(-65,217),(-65,334),(325,501),(325,382)])]
drawing['ł']=base['l']+[wind([(-64,217),(-64,334),(257,501),(257,382)])]
drawing['Ŋ']=base['N']+[box(442,-145,161,145),box(326,-145,116,108)]
drawing['ŋ']=base['n']+[box(349,-145,165,145),box(233,-145,116,108)]
drawing['Ŧ']=base['T']+[box(100,322,378,109)]
drawing['ŧ']=base['t']+[box(239,192,147,96)]
drawing['ĸ']=move(base['k'],sy=.64)
drawing['ſ']=base['f']
drawing['ŀ']=base['l']+[box(229,369,112,112)]
drawing['Ŀ']=base['L']+[box(272,369,124,124)]
drawing['ŉ']=move(base['n'],dx=148)+move(drawing["'"],dy=-50,sx=.82)
drawing['Ĳ']=base['I']+move(base['J'],dx=443)
drawing['ĳ']=base['i']+move(base['j'],dx=88)
drawing['ℓ']=base['l']
marks={
    '\u0300': [wind([(0,137),(115,137),(212,0),(99,0)])],
    '\u0301': [wind([(0,0),(97,137),(212,137),(113,0)])],
    '\u0302': [wind([(0,0),(110,137),(227,137),(337,0),(213,0),(169,56),(124,0)])],
    '\u0303': move(drawing['~'],dy=-135,sx=.71,sy=.69),
    '\u0304': [box(0,24,272,71)],
    '\u0306': [wind([(0,133),(89,133),(120,81),(170,81),(203,133),(292,133),(250,18),(42,18)])],
    '\u0307': [box(0,13,107,107)],
    '\u0308': [box(0,13,102,102),box(144,13,102,102)],
    '\u030a': [wind([(0,37),(0,109),(41,149),(115,149),(156,109),(156,37),(115,0),(41,0)]),box(50,48,56,54)[::-1]],
    '\u030b': [wind([(0,0),(83,135),(183,135),(94,0)]),wind([(133,0),(216,135),(316,135),(227,0)])],
    '\u030c': [wind([(0,137),(124,137),(169,81),(213,137),(337,137),(227,0),(110,0)])],
    '\u0327': [wind([(91,0),(166,0),(132,-69),(220,-69),(220,-133),(171,-171),(0,-171),(0,-109),(111,-109),(111,-92),(42,-92)])],
    '\u0328': [wind([(108,0),(186,0),(91,-89),(91,-112),(188,-112),(188,-178),(48,-178),(0,-133),(0,-91)])],
}
spacing_accents={'¨':'\u0308','¯':'\u0304','´':'\u0301','¸':'\u0327','˘':'\u0306','˙':'\u0307','˚':'\u030a','˛':'\u0328','˝':'\u030b','ˇ':'\u030c'}
for char,mark in spacing_accents.items():
    drawing[char]=move(marks[mark],dy=510 if mark<'\u0320' else 225)

for char in '¢¤¥€†µÆæŒœØøÐðÞþĐđĦħŁłŊŋŦŧ':
    polygons=[]
    for contour in drawing[char]:
        area=sum(x*v-y*u for (x,y),(u,v) in zip(contour,contour[1:]+contour[:1]))
        if area>0 and polygons:
            polygons[-1].append(contour)
        else:
            polygons.append([contour])
    drawing[char]=union_polygons(polygons)

glyphs={}
cmap={}
def save(char, contours, advance=None, offset=None):
    name=glyph_name(char)
    shift=40-min((x for c in contours for x,_ in c),default=0) if offset is None else offset
    moved=move(contours,dx=shift)
    glyphs[name]={'contours':moved,'advance':advance if advance is not None else (width(moved)+40 if moved else 312)}
    cmap[str(ord(char))]=name
    return name

for char,contours in drawing.items():
    save(char,contours)

for cp in range(0xa0,0x180):
    char=chr(cp)
    if char in drawing:
        continue
    decomposition=ud.normalize('NFD',char)
    if len(decomposition)<2 or decomposition[0] not in base:
        raise ValueError(f'Original drawing missing for {char} U+{cp:04X}')
    original=decomposition[0]
    contours=base[{'i':'ı','j':'ȷ'}.get(original,original)]
    for mark in decomposition[1:]:
        above=mark<'\u0320'
        accent=marks[mark]
        contours=contours+move(accent,dx=(width(contours)-width(accent))/2,dy=top(contours)+36 if above else -22)
    save(char,contours)

fea=[]
for mark,contours in marks.items():
    name=save(mark,contours,advance=0,offset=-width(contours)//2)
    cls='top' if mark<'\u0320' else 'bottom'
    fea.append(f'markClass {name} <anchor 0 0> @{cls};')
fea.append('feature mark {')
for char,contours in {**base_source,**drawing}.items():
    if char.isalpha():
        x=width(contours)//2+40
        fea.append(f'pos base {glyph_name(char)} <anchor {x} {top(contours)+36}> mark @top <anchor {x} -22> mark @bottom;')
fea.append('} mark;')
(ROOT/'source/marks.fea').write_text('\n'.join(fea)+'\n')
(ROOT/'source/outlines.json').write_text(json.dumps({'glyphs':glyphs,'cmap':cmap},sort_keys=True,separators=(',',':'))+'\n')
