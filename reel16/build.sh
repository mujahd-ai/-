cat head.js scenes.js > film.js; python3 - <<'P'
import re
m=open('main.js').read(); l=[x for x in open('../reel15/film.js') if x.startswith('const a = V.a, b = V.b')][0].replace('const a = V.a, b = V.b, LN','const LN').rstrip()
l=re.sub(r'\b([ab])\[(\d+)\]',r'V.\1[\2]',l)
open('film.js','a').write(m.replace('//LN',l))
P
