"""GlTF envelope checks. Does not claim conformance certification."""
from pathlib import Path
from PIL import Image
import struct,json,io,sys
base=Path(__file__).resolve().parent.parent
models=[Path(x) for x in sys.argv[1:]]
if not models:
 models=list(base.glob('*.glb'))+list((base/'assets').glob('*/*.glb'))
if not models:
 raise SystemExit('Pass a path to the exported GLB: python source/check_assets.py path/to/model.glb')
for p in models:
 data=p.read_bytes()
 magic,vers,size,n,typ=struct.unpack_from('<4sIIII',data)
 assert magic==b'glTF' and vers==2 and size==len(data) and typ==0x4e4f534a
 j=json.loads(data[20:20+n]);nb,bt=struct.unpack_from('<II',data,20+n);buf=data[28+n:28+n+nb];assert bt==0x004e4942 and len(buf)==nb and len(j['buffers'])==1 and 'uri' not in j['buffers'][0]
 assert not j.get('cameras') and not j.get('extensions',{}).get('KHR_lights_punctual') and not any('uri' in im for im in j['images'])
 for v in j['bufferViews']:assert v['buffer']==0 and (v.get('byteOffset',0)+v['byteLength'])<=len(buf)
 pv=[t for m in j['meshes'] for t in m['primitives']]
 assert all(t.get('mode',4)==4 and 'POSITION' in t['attributes'] and 'NORMAL' in t['attributes'] for t in pv)
 assert all('pbrMetallicRoughness' in m for m in j['materials'])
 ims=[]
 for im in j['images']:
  v=j['bufferViews'][im['bufferView']];off=v.get('byteOffset',0);img=Image.open(io.BytesIO(buf[off:off+v['byteLength']]));img.load();ims.append(f"{im['name']} {img.size[0]}×{img.size[1]} {img.format}")
 tris=sum(j['accessors'][t['indices']]['count']//3 for t in pv)
 info=f"""# Проверка оригинальной модели

- Файл: {p.name}; GLB 2.0, {len(data):,} байт.
- Узлы: {len(j['nodes'])}; треугольники: {tris:,}; PBR-материалы: {len(j['materials'])}.
- Карты внедрены, проверены декодером изображений: {', '.join(ims)}.
- Проверены длина контейнера и диапазоны всех буферов; все примитивы треугольные, снабжены позициями и нормалями. Внешних URI, камер и света в доставляемом GLB нет.
- Это структурная проверка собственного файла, а не утверждение о сертификации glTF или замер FPS на реальном телефоне.
"""
 (p.parent/'MODEL_QA.md').write_text(info);print(info)
