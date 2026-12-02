#!/usr/bin/env bash
# 캔버스 노드에 실제로 들어간 입력이 검사를 통과한 것과 같은지 확인한다: 프롬프트(글자 그대로), 설정, 참조 순서.
# 사용: bash 검사/캔버스대조.sh <node-id> <검사한 프롬프트.txt>
# 종료 코드 0=일치, 1=불일치 또는 적용 가능한 검사 기록 없음.
set -uo pipefail
NODE="${1:?node-id}"; NEW="${2:?검사한 프롬프트 파일}"; RES="${NEW%.*}.검사결과.txt"
[ -s "$RES" ] || { echo "불일치: 검사 결과 파일 없음 ($RES)"; exit 1; }
ST=$(sed -n '1s/^검사 상태: //p' "$RES")   # 검사기가 첫 줄에 직접 써 둔 상태만 믿는다
[ "$ST" = "통과" ] || { echo "불일치: 검사 상태가 '통과'가 아님 (${ST:-기록 없음}) → 적용 불가"; exit 1; }
[ "$(sed -n 's/^프롬프트 sha256: //p' "$RES")" = "$(sha256sum "$NEW" | cut -d' ' -f1)" ] || { echo "불일치: 검사 뒤에 프롬프트 파일이 바뀜 → 다시 검사"; exit 1; }
SHEET=$(sed -n 's/^변경표: //p' "$RES")
[ -s "$SHEET" ] && [ "$(sed -n 's/^변경표 sha256: //p' "$RES")" = "$(sha256sum "$SHEET" | cut -d' ' -f1)" ] || { echo "불일치: 검사 뒤에 변경표가 바뀌었거나 없음 → 다시 검사"; exit 1; }
J=$(dreamina-canvas node show --node-id "$NODE" --format json 2>&1)
node -e '
const fs=require("fs"); let j; try { j=JSON.parse(process.argv[1]); } catch(e) { console.log("불일치: 노드를 읽지 못함"); process.exit(1); }
const n=j.data&&j.data.nodes&&j.data.nodes[0]&&j.data.nodes[0].node; if(!n||!n.generation||typeof n.generation.prompt!=="string"){console.log("불일치: 노드에 프롬프트가 없음");process.exit(1);}
const g=n.generation; let bad=0;
// 프롬프트: 글자 그대로. 허용하는 차이는 파일 끝 줄바꿈 하나뿐
const want=fs.readFileSync(process.argv[2],"utf8").replace(/\r?\n$/,""), have=g.prompt;
if (want===have) console.log("프롬프트: 일치");
else { let i=0; while(i<want.length&&want[i]===have[i]) i++; console.log("프롬프트: 불일치 ("+i+"번째 글자부터)"); console.log("  검사한 글: …"+JSON.stringify(want.slice(Math.max(0,i-30),i+50))); console.log("  캔버스 글: …"+JSON.stringify(have.slice(Math.max(0,i-30),i+50))); bad=1; }
// 설정과 참조 순서: 변경표 "## 새 설정"과 비교
const sheet=fs.readFileSync(process.argv[3],"utf8"); const m=sheet.split(/^## 새 설정\s*$/m)[1]; const set=(m||"").split(/^## /m)[0];
const get=k=>{const r=set.match(new RegExp("^"+k+":\\s*(.*)$","m"));return r?r[1].trim():"";};
const cmp=(k,v)=>{const w=get(k); const ok=String(v).toLowerCase()===w.toLowerCase(); console.log(k+": 캔버스 "+v+" / 변경표 "+w+(ok?"  일치":"  불일치")); if(!ok) bad=1;};
cmp("모델",g.model); cmp("모드",g.mode); cmp("길이",g.durationSeconds); cmp("해상도",g.resolution); cmp("비율",g.ratio); cmp("개수",g.outputCount);
const refs=(g.references||[]).map(r=>r.id), wantRefs=(get("참조\\(순서\\)").match(/node_[a-z0-9]+/g)||[]);
const ok=refs.join(",")===wantRefs.join(","); console.log("참조 순서: "+(ok?"일치":"불일치")+"\n  캔버스: "+refs.join(" / ")+"\n  변경표: "+wantRefs.join(" / ")); if(!ok) bad=1;
console.log(bad?"결과: 불일치 → 고치고, 글이 바뀌었으면 다시 검사":"결과: 일치"); process.exit(bad);
' "$J" "$NEW" "$SHEET"
