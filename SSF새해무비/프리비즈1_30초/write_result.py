"""이미 측정한 JSON과 직접 본 그리드 설명을 결과.txt로 정리한다. 블렌더로 실행 가능."""
import os, json, ast
HERE=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE,'make_previz1.py'),encoding='utf-8') as f: tree=ast.parse(f.read())
def literal(name):
 return ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in x.targets)))
shots=literal('SHOTS'); colors=literal('COLORS')
role_ko={'hero':'주인공(빨강)','child1':'아이1(노랑)','child2':'아이2(초록)','upstairs':'2층 인물(파랑)','waiter':'웨이터(보라)','skater':'스케이터(청록)'}
audits={}
for part in 'ABC':
 path=os.path.join(HERE,'audit_'+part+'.json')
 with open(path,encoding='utf-8') as f: q=json.load(f)
 q['중간초']=[(a+b-1)/48 for _,a,b in shots[part]]
 with open(path,'w',encoding='utf-8') as f: json.dump(q,f,ensure_ascii=False,indent=2)
 audits[part]=q
def compact(v):
 if isinstance(v,float): return f'{v:.4f}'.rstrip('0').rstrip('.')
 if isinstance(v,(list,tuple)): return '('+','.join(compact(x) for x in v)+')'
 if isinstance(v,dict): return '; '.join(f'{k}={compact(x)}' for k,x in v.items())
 return str(v)
lines=['SSF 프리비즈 1 결과','A 9.5초 + B 11.5초 + C 9초 = 30초. 기준: 변경표.md의 바꾸는 것.','',
'(a) 정한 세부값',
'단위 m, 컷별 X축 100m 분리 세트. 인물 정면 -Y. 키는 머리를 곧게 세운 기준.',
'몸통 높이/폭/깊이=키×.76/.29/.18; 머리=.24/.25/.23. 눈 반지름=키×.012, 입 폭=키×.10·높이 .006. 인체는 두 블록뿐.',
'집 3.4×3×3.4(2층 집 높이6), 지붕4.2×3.8, 처마 끝들림 .18. 정자4기둥·폭4.8·깊이3.6·처마높이3.2, 선물7개와 등불 자리1개.',
'선물 .42×.34×.32(썰매 화물은 .72배), 썰매1.1×.65, 쇼핑백 .42×.20×.36·손잡이 .06, 스키 .10×1.5 두 판.',
'썰매는 등가속도 감속: v=1.5−t(0~1.5초), 이동1.125. 앞끝과 주인공 몸통 사이 간격 .6000(루트까지 .7512).',
'쇼핑백: Z는 smoothstep으로5→1.1, X=.25sin(2πt/1.2), 기울기15°sin(2πt/1.2), 끝6프레임만 감쇠. Y=-1.45→0, 주인공Y=.25.',
'설산 비탈6°, 8a 주인공 이동2m/29프레임. 스키는(−2,1.8)→(2,−1.8), 약2.75m/s. 엔딩은 글자가 아닌 곡선 하나.',
'아침/낮/석양: 빛 방향(−.15,.45,.12)/(−.4,−.3,1)/(.5,.3,.12). Workbench의 빛색 한계는 배경·소품 RGB 배율(1,.93,.83)/(1,1,1)/(1,.74,.51)로 표현. 인물 RGB는 유지.',
'4d 초점거리는 아이1 얼굴 기준, 조리개 f/0.6. 해상도1280×720, Workbench 오브젝트색·그림자 켬, H.264, 24fps.',
'카메라 세부(컷 로컬 시작좌표 → 끝좌표 / 렌즈mm; 주시점·회전은 make_previz1.py 첫 docstring 및 audit JSON):']
for part in 'ABC':
 for shot,_,_ in shots[part]:
  c=audits[part]['카메라'][shot]; p0,p1=[x['position'] for x in c['endpoint']]
  lines.append(f'{part}/{shot}: {compact(p0)}'+(' → '+compact(p1) if p0!=p1 else ' 고정')+f" / {compact(c['lens'])}mm")
lines.extend(['','(b) 숫자 검사 표','모든 컷의 매 프레임 활성 카메라를 검사. 이동 시작·끝은 실제 위치 변화에서 역산.','부분 | 항목 | 명세/기대 | 측정 | 판정'])
for part in 'ABC':
 for row in audits[part]['검사']:
  label=row['항목']; actual=row['측정']; expect=row['명세/기대']
  for role,ko in role_ko.items():
   if label.endswith(' '+role): label=label[:-len(role)]+ko
  if label=='렌더': actual='1280×720 / 24fps / Workbench / OBJECT / 그림자ON / H264'
  if label=='완성 MP4 디코드': actual=compact(actual)
  if label.startswith('인물 구성'): actual='각 인물 인체·얼굴 메시5개; 스키소품 제외'
  lines.append(f"{part} | {label} | {compact(expect)} | {compact(actual)} | {row['판정']}")
lines.extend(['인물 단색RGB: '+', '.join(f'{role_ko[role]}={compact(c)}' for role,c in colors.items()),
'프레임 반올림 차이: 클로시 .4→.416667초(+.016667), 9b .8→.791667초(−.008333)는 원문과 불일치로 표기했다. 약2.3초 낙하는2.291667초, 정지11프레임=.458333초.',
'','(c) 그리드 설명 — 왼→오, 위→아래. 모든 인물은 지정 단색이며 팔·다리·손 없음.'])
desc={
'A':[
'1: 작은 마을이 중앙 아래, 설산이 뒤, 해가 산 위. 높은 앵글이며 인물 없음.',
'2a: 대문이 뒤, 빨강 주인공은 중앙 오른쪽. 얼굴은 오른쪽 위; 컷 처음 오른쪽 끝에서 마지막 가운데 왼쪽으로 이동해 보임.',
'2b: 종이 중앙 위, 대문 가로보와 창살이 뒤. 인물 없음.',
'3: 상자3개 썰매는 중앙 왼쪽, 빨강 주인공은 오른쪽. 얼굴은 썰매 쪽(왼쪽), 카메라가 낮음.',
'4a: 창틀이 전경을 가림. 빨강 왼쪽, 노랑·초록 오른쪽. 주인공은 오른쪽, 아이들은 왼쪽을 향함.',
'4b: 빨강 머리·윗몸이 크게 보임. 옆얼굴은 오른쪽 아래로25° 숙이며 얼굴면이 얇게 보임.',
'4c: 눈 배경의 상자가 중앙 오른쪽으로 넘어가는 중. 인물 없음.',
'4d: 노랑 아이1이 왼쪽 크게, 초록 아이2가 오른쪽 뒤에 흐리게 보임. 둘 다 왼쪽 위를 봄.'],
'B':[
'5a: 2층 집 중앙, 파랑 인물이 발코니 위쪽 중앙, 작은 쇼핑백이 머리 위. 얼굴은 카메라 쪽.',
'5b: 쇼핑백은 하늘의 중앙 위쪽, 빨강 주인공 머리는 아래 가장자리로 들어오는 중. 얼굴은 아직 대부분 화면 밖; 착지 때 정면.',
'6a: 눈 배경 중앙의 상자가 오른쪽에서 왼쪽으로 전달되는 중. 인물 없음.',
'6b: 흰 눈 배경만 보임. 인물·상자 없음; 단색 배경이라 휩팬의 흐름은 식별하기 어려움.',
'6c: 상자가 중앙 위쪽에서 아래 받는 자리로 내려가는 중. 인물 없음.',
'6d: 상자가 오른쪽에서 중앙으로 들어와 거의 멈춘 모습. 인물 없음.',
'7a: 호수·바 중앙, 빨강 주인공은 왼쪽 앞에서 바 쪽(뒤)을 봄. 보라 웨이터는 테이블 뒤에서 카메라 쪽, 의자는 좌우.',
'7b: 보라 웨이터는 중앙에서 카메라를 향함. 클로시가 가슴 앞, 테이블과 의자는 왼쪽. 테이블 오른쪽 옆으로1m 접근.',
'7c: 청록 스케이터가 중앙 앞에서 오른쪽을 향함. 빨강은 왼쪽 뒤, 보라는 테이블 뒤. 얼굴은 각각 바 쪽/카메라 쪽.',
'7d: 들린 클로시가 중앙 위, 선물상자가 중앙 아래, 테이블이 배경. 인물 없음.',
'7e: 하이앵글 빨강 얼굴 클로즈업. 머리 윗면과 점눈·입이 보이며 아래를 봄.',
'7f: 청록 스케이터가 왼쪽 앞을 왼쪽으로 지나감. 바는 뒤, 빨강은 바 쪽, 보라는 카메라 쪽.'],
'C':[
'8a: 설산 아래 아주 작은 빨강 인물이 중앙 왼쪽에서 오른쪽으로 감. 썰매는 그 왼쪽 뒤; 얼굴 세부는 작아 식별 불가.',
'8b: 빨강 뒷모습이 중앙, 썰매가 바로 아래 뒤, 산이 위쪽. 얼굴은 산을 향해 보이지 않음.',
'9a: 정자는 중앙 뒤, 선물은 처마 아래, 빨강과 썰매는 왼쪽 앞에서 진입. 얼굴은 정자 쪽으로 돌아 보이지 않음.',
'9b: 빨강은 왼쪽 뒷모습, 선물 더미는 중앙 오른쪽, 놓는 상자는 더미 위로 이동 중. 얼굴은 더미 쪽.',
'10: 빨강 머리 윗면과 스키 두 판이 중앙. 수직 부감, 오른쪽 아래 대각선으로 이동. 얼굴은 내려다본 머리에 가려지고 썰매 없음.',
'11: 따뜻한 눈 바닥 중앙에 어두운 비문자 곡선이 그려지는 중. 인물·썰매 없음.']}
for part in 'ABC':
 lines.append(part+' 그리드 시각(부분 안 초): '+', '.join(compact(t) for t in audits[part]['중간초']))
 lines.extend(desc[part])
lines.extend(['','(d) 남은 문제 / 변경표와 다른 점',
'불일치: 6b는 카메라가5프레임 간격에 약64° 돌지만 단색 눈에 표식·질감이 없어 “눈이 흐르는” 느낌이 거의 읽히지 않는다. 명세 밖 표식은 추가하지 않았다.',
'불일치: .4초·.8초의 정확한 시간은24fps 정수 프레임으로 불가능하며 위 표처럼 반올림했다. 컷 경계·부분 길이는 모두 일치.',
'Workbench의 실제 유색 광원 대신 배경·소품 색 배율로 시간대를 근사했다. 저장된 B.blend를 다시 렌더할 때 시간대별 그림자 방향을 재생하려면 내부 SSF_TimeOfDay.py 자동실행 또는 수동실행이 필요하다. 제작 스크립트 실행과 MP4에는 적용됨.',
'그리드는 정지 화면이므로 속도감·컷 연결의 미감은 판정하지 않았다. 전경은 높은 앵글·아래 마을·뒤 설산·산 위 해 배치이며, 완성 건축 질감과 얼굴·손 연기는 이번 블록 프리비즈 범위 밖이다.',
'생성물: make_previz1.py, previz1_A/B/C.blend·mp4, grid_A/B/C.png. 검사 근거: audit_A/B/C.json 및 render_A/B/C.log. .blend1 백업 없음.'])
with open(os.path.join(HERE,'결과.txt'),'w',encoding='utf-8') as f: f.write('\n'.join(lines)+'\n')
print('RESULT_WRITTEN',len(lines),'lines')
