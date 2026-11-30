#!/usr/bin/env python3
"""Amplía Carta Horizontal de V1.7.10 a cinco locales, conservando 622."""
import json, pathlib, sys, zipfile
if len(sys.argv) != 3:
    raise SystemExit("Uso: python ampliar_carta_horizontal_v1_7_11.py BASE.js|BASE.zip DESTINO.js")
src, dst = map(pathlib.Path, sys.argv[1:])
if src.resolve() == dst.resolve() or dst.exists():
    raise SystemExit("El destino debe ser nuevo.")
if zipfile.is_zipfile(src):
    with zipfile.ZipFile(src) as z:
        candidates = [n for n in z.namelist() if n.lower().endswith('.js') and 'cloudflare' in n.lower() and not n.startswith('__MACOSX/')]
        if len(candidates) != 1:
            raise SystemExit("Extrae el Worker V1.7.10 .js del ZIP y úsalo directamente.")
        raw = z.read(candidates[0])
else:
    raw = src.read_bytes()
s = raw.decode('utf-8')
i = s.index('const G=') + len('const G=')
g, _ = json.JSONDecoder().raw_decode(s[i:])
a = g['/app.js']['body']
old = "function cyd82Pilot(){const p=CYD_PROFILE();return p?.role==='store'&&String(p.code).replace(/^0+(?=\\d)/,'')==='622'&&String(a.local).replace(/^0+(?=\\d)/,'')==='622';}"
new = "function cyd82Pilot(){const p=CYD_PROFILE(),code=String(p?.code??'').replace(/^0+(?=\\d)/,''),local=String(a.local??'').replace(/^0+(?=\\d)/,'');return p?.role==='store'&&code===local&&['622','186','504','579','198','541'].includes(code);}"
assert a.count(old)==1, "La regla del piloto no coincide; no se modificó nada."
assert a.count('V1.7.10 SBA')==1 and a.count('cyd83-price-run')>=2, "No es el diseño V1.7.10 esperado."
assert a.count('piloto local 622')==1, "La etiqueta esperada no coincide."
assert s.count("version:'V1.7.10',servicio:")==1, "Versión Worker inesperada."
a2 = a.replace(old,new,1).replace('piloto local 622','locales habilitados',1).replace('V1.7.10 SBA','V1.7.11 SBA',1)
asset = s.index('"/app.js":',i)
body = s.index('"body":',asset)+len('"body":')
original,n=json.JSONDecoder().raw_decode(s[body:])
assert original==a
out=s[:body]+json.dumps(a2,ensure_ascii=False)+s[body+n:]
out=out.replace("version:'V1.7.10',servicio:","version:'V1.7.11',servicio:",1)
g2,_=json.JSONDecoder().raw_decode(out[i:])
assert g2['/app.js']['body']==a2
g2['/app.js']['body']=a
assert g2==g, "Se detectaron cambios fuera de app.js."
dst.write_bytes(out.encode('utf-8'))
print("Worker generado:",dst)
print("Locales habilitados: 622, 186, 504, 579, 198, 541")
