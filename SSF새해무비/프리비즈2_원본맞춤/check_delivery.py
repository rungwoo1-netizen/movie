import os,json,struct,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE=Path(__file__).resolve().parent
OUT=(HERE/'../../../원본프레임').resolve()
def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def png_size(path):
 with path.open('rb') as fp:header=fp.read(24)
 assert header[:8]==b'\x89PNG\r\n\x1a\n',path
 return struct.unpack('>II',header[16:24])
manifest=read('source_manifest.json')
for item in manifest:assert png_size(OUT/item['file'])==(1280,720),item['file']
for path in OUT.glob('TREE_*.png'):assert png_size(path)==(1280,720),path
total=0;points=0;bad=0
for part in 'ABCDE':
 for ext in ('blend','mp4'):assert (HERE/f'previz2_{part}.{ext}').stat().st_size>1000
 d=read('audit_'+part+'.json');v=read('verified_'+part+'.json')
 assert all(c['pass'] for c in v['checks']),[c for c in v['checks'] if not c['pass']]
 assert png_size(OUT/f'비교_{part}.png')==(1536,168*len(d['shots']))
 assert (HERE/f'verified_{part}.json').stat().st_mtime>(HERE/f'previz2_{part}.blend').stat().st_mtime
 total+=d['render']['frames'];points+=len(v['points']);bad+=sum('어긋남' in z['status'] for z in v['points'])
assert total==1035,total
assert not list(HERE.glob('*.blend1'))
assert not list(HERE.glob('비교_*.png'))
assert not list(HERE.glob('*_*.png')),'이미지는 검증렌더/ 또는 원본프레임/에만 둔다'
print(f'파일 검사 통과: {len(manifest)}개 원본 샘플 / 5개 blend·MP4·비교 / {total}f / 측정·참고 {points}항목 / 어긋남 {bad}항목')
