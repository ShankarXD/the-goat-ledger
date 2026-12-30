# Letter shapes for the 3D lettering: reads the two fonts (npm i @fontsource/texturina @fontsource/sofia-sans-extra-condensed somewhere) and writes assets/type.json.
# python3 scripts/type.py <folder that holds @fontsource>      needs fonttools, brotli and skia-pathops (only here, not on the render machines)
import sys, json
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import pathops
src = sys.argv[1]; out = {}
want = [chr(c) for c in [*range(33, 127), *range(0xA1, 0x180), 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x2116, 0x20AC]]
for name, fam, w in (('ledger', 'texturina', 900), ('stat', 'sofia-sans-extra-condensed', 800)):
    G = {}; K = {}
    for sub in ('latin', 'latin-ext'):
        f = TTFont(f'{src}/{fam}/files/{fam}-{sub}-{w}-normal.woff2'); cm = f.getBestCmap(); gs = f.getGlyphSet(); cap = f['OS/2'].sCapHeight or 700; k = 1000 / cap
        if name == 'ledger':  # lining numerals stand as high as the capitals
            try:
                sub1 = next((r.Feature.LookupListIndex for r in f['GSUB'].table.FeatureList.FeatureRecord if r.FeatureTag == 'lnum'), [])
                for li in sub1:
                    for st in f['GSUB'].table.LookupList.Lookup[li].SubTable: cm = {c: (getattr(st, 'mapping', {}) or {}).get(g, g) for c, g in cm.items()}
            except KeyError: pass
        for ch in want:
            if ch in G or ord(ch) not in cm: continue
            g = cm[ord(ch)]; p = pathops.Path(); gs[g].draw(p.getPen(glyphSet=gs)); p.simplify(fix_winding=True, keep_starting_points=False)
            pen = DecomposingRecordingPen(gs); p.draw(pen); c = []; n = lambda q: [round(q[0] * k), round(q[1] * k)]
            for op, a in pen.value:
                if op == 'moveTo': c += ['M', *n(a[0])]
                elif op == 'lineTo': c += ['L', *n(a[0])]
                elif op == 'qCurveTo':  # several control points in one go: the points between them are implied
                    pts = list(a)
                    if pts[-1] is None: pts = pts[:-1]; m = ((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2); c += ['M', *n(m)]; pts.append(m)  # a round shape without any corner point
                    for i in range(len(pts) - 1):
                        e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); c += ['Q', *n(pts[i]), *n(e)]
                elif op == 'curveTo': c += ['C', *n(a[0]), *n(a[1]), *n(a[2])]
                elif op == 'closePath': c += ['Z']
            G[ch] = [round(gs[g].width * k), ' '.join(map(str, c))]
        G.setdefault(' ', [round(gs[cm.get(32, '.notdef')].width * k), ''])
    out[name] = G
json.dump(out, open('assets/type.json', 'w'), ensure_ascii=False, separators=(',', ':')); print({k: len(v) for k, v in out.items()})
