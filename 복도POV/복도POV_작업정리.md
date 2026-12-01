> **옛 버전.** 걸음 속도와 오른쪽 커플 시선 등은 폐기됨. 최신은 `프리비즈6_시댄스_프롬프트.md`.

# 복도 파티 1인칭 POV 패션필름: 작업 정리 (Claude 채팅 → Claude Code 인계)

참고 이미지는 `복도POV/` 폴더에 있다: 00 원본, 01~03 완성 스틸, 04 9컷 스토리보드, 05·06 실패한 영상의 프레임 시트.

작성: 2026-12-01 / 도구: Dreamina (이미지 편집, 캔버스 9컷 스토리보드), Seedance 2.5 (영상)

## 대화 규칙
- 설명과 대화는 **한국어**로 한다.
- 이미지·영상 생성 **프롬프트 자체는 영어**로 쓴다.
- 사용자 지시를 그대로 따르지만 말고, 이상한 점은 **의견을 낸다**.
- 사용자가 "이해했어?"라고 물으면 **이해한 내용을 먼저 정리해서** 답한다.

## 원본 소스
- 원본 키비주얼은 광각(약 24mm) 사진이다. 크림색 플라스터 벽, 양옆 아치, 황동 벽등, 헤링본 바닥이 있는 긴 복도에서 열리는 저녁 파티 장면이다.
- 인물 5명:
  - 긴 머리 남자: 웨이브 갈색 머리, 네이비 퀼팅 패딩, 샴페인. 오른쪽 앞에 서 있고 카메라를 본다.
  - 왼쪽 쌍(두 여자):
    - 짧은 머리 여자: 짧은 검은 머리, 빨간 터틀넥, 갈색 가죽 칼라의 검정 롱코트
    - 곱슬머리 여자: 하운드투스 크롭 재킷, 퍼 칼라, 프릴 하이넥
  - 오른쪽 쌍(커플):
    - 선글라스 여자: 긴 갈색 직모, 작은 타원 선글라스, 하늘색 새틴 셔츠, 회색 스팽글 코트
    - 키 큰 남자: 크림 카디건, 흰 티셔츠, 블랙 모노그램 크로스백
- 주인공은 키 160cm 정도의 여자다. 카메라 = 주인공의 시선(1인칭)이다.

## 완성된 스틸 컷
Dreamina 이미지 편집으로 만들었다.
1. 긴 머리 남자 클로즈업: 85mm, 카메라 정면 눈맞춤, 샴페인 잔
2. 왼쪽 쌍 최종: 망원(200mm). 곱슬머리 여자가 어깨 너머로 눈인사한다. 짧은 머리 여자는 왼쪽 끝에서 잘리고 흐리게 나온다. **사용자가 "이 느낌 좋다"고 확정한 컷이다.**
3. 오른쪽 쌍 최종: 선글라스 여자가 메인이고, 카디건 남자는 오른쪽 앞에서 잘린 옆얼굴로 나온다.

스틸 작업에서 배운 점:
- 잘 나온 결과를 다시 다듬을 때는 **그 결과 이미지 1장 + 짧은 수정 프롬프트만** 넣는다. 원본과 이전 긴 프롬프트는 넣지 않는다.
- "스쳐 지나가는 느낌"을 내는 요소: 인물을 화면 가장자리에 두기, 앞사람이 잘리며 흐리게 나오는 레이어, 비스듬한 각도, 몸은 서로를 향하고 고개·눈만 돌리기.

## 영상의 목표 (사용자 의도 확정본)
- **주인공이 빠른 걸음으로 복도를 지나가며 스치듯 눈인사하는** 영상이다. 코파카바나(굿펠라스) 같은 느낌이다.
- 공간: **살짝 좁은 비밀통로 같은 느낌**이다. 휑하면 안 된다.
- 렌즈: **망원으로 당겨서** 빈 공간이 안 보이게 한다.
- **복도 끝(소실점)이 보이면 안 된다.** 알아볼 수 없는 블러 군중 뒷모습이 앞을 가리는 것은 좋다. 9컷 스토리보드 마지막 컷이 이 느낌이었다.
- 블러 군중은 장면 사이를 끊는 칸막이(까만 화면)가 **아니다.** 화면 안에서 계속 스쳐 지나가는 사람들이다.
- 카메라는 항상 **앞으로 전진**한다. 짐벌처럼 부드럽게 미끄러지지 않고, **사람이 걷는 흔들림**이 있다.
- **컷을 나눈다.** 카메라 무빙만으로 이어 가지 않는다.
- 눈인사할 때 카메라가 휙 돌면 안 된다. 주인공은 **고개는 거의 그대로, 눈동자만** 움직인다. 각도는 컷으로 미리 잡는다.
- **매우 빠르다.** 거의 스치는 수준이다. 인물 한 명이 화면에 걸리는 시간은 약 1초다.
- 눈인사하는 사람: **긴 머리 남자, 왼쪽 쌍(곱슬머리 여자 중심)만.**
- **오른쪽 쌍은 눈인사하지 않는다.** 원본에서도 카메라를 안 본다. 둘만의 대화에 빠져 있고, 주인공은 그냥 스쳐 지나간다.
- 첨부 이미지는 **얼굴·의상·조명 참고용**이다. 사진 속 장면이나 포즈를 재연하는 용도가 아니다.

## 실패 기록 (반복하지 말 것)
1. 1차 영상: 사람마다 멈춰서 화면 중앙에 두고 비췄다. 블러 손님이 까만 칸막이 컷이 됐다. 원인은 블러 손님을 독립 장면으로 쓰고, 장면마다 2~3초씩 배정한 것이다.
2. 2차 영상 (원본 복도 이미지를 이미지 1로 넣음): **원본 광각 구도를 그대로 움직인 영상**이 됐다. 소실점이 정면에 보였고, 컷이 거의 없었고, 꺾어 나간 곳이 거대한 연회장이 됐다. Seedance는 첫 참고 이미지의 구도를 강하게 따라간다. 85mm라고 써도 무시됐다. 비밀통로 느낌도 프롬프트에 빠져 있었다.

## 현재 다음 시도
Seedance 2.5에 이미지 3장을 넣는다. **원본 복도 이미지는 뺀다.**
- image 1 = 긴 머리 남자 클로즈업
- image 2 = 왼쪽 쌍 최종(곱슬머리 여자)
- image 3 = 오른쪽 쌍 최종(선글라스 여자)
- 길이: 10초 (8초가 가능하면 8초를 추천. 그 경우 Shot 8을 7.3–8s로 바꾼다)

```
A 10-second first-person POV fashion film, fast-paced, edited in eight quick hard cuts, set in a narrow, intimate secret passage of an old palace during a candlelit evening party: tight cream plaster walls close on both sides, small arched niches, brass wall sconces, framed photos, herringbone wood floor. The passage is so narrow that guests stand close along the walls and brush past shoulder to shoulder. Images 1, 2 and 3 are references for the people's faces and outfits and for the color, lighting and bokeh only; do not recreate their poses or compositions.

Camera: the viewer is a woman about 160cm tall walking fast, almost hurrying, slipping quickly past everyone. Every shot is handheld on a long telephoto lens (135mm), tight framing, very shallow depth of field, creamy golden bokeh, strong walking footstep bounce and sway, motion blur on everything passing close to the lens. People rush past the frame in under a second; nothing lingers. Faces stay sharp only for the split second of eye contact. Never a wide shot, never a view down the length of the passage; the end of the passage is never visible. The frame is always full of people, walls and bokeh. Her head stays forward and only her eyes move; the camera never swings toward anyone.

Shot 1 (0-1.2s): rushing forward through the tight passage, blurred shoulders and backs of guests streaking past inches from the lens.
Hard cut. Shot 2 (1.2-2.3s): on the right, the young man from image 1 (wavy brown hair, navy puffer jacket, champagne flute) flashes past, catching her eye with a split-second half-smile.
Hard cut. Shot 3 (2.3-3s): a blurred shoulder sweeps across the lens.
Hard cut. Shot 4 (3-4.3s): on the left, the two women from image 2 chatting face to face against the wall; the curly-haired woman in the houndstooth jacket with fur collar flicks a quick, charming knowing smile at her as she whips past, without breaking her conversation.
Hard cut. Shot 5 (4.3-5s): blurred guests and a passing champagne glass streak past.
Hard cut. Shot 6 (5-6.3s): on the right, the couple from image 3 absorbed in each other, the tall man in the cream cardigan talking and the woman with small oval sunglasses smiling at him; neither looks at the camera, they slide past in a blur.
Hard cut. Shot 7 (6.3-7.3s): squeezing between two blurred guests, sconce lights streaking.
Hard cut. Shot 8 (7.3-10s): she turns quickly into an even narrower, darker bend of the passage, blurred silhouettes of guests rushing past, warm bokeh, the fast walk continuing.

Only these five people show clear faces; everyone else stays an unrecognizable blurred passerby. Keep their exact faces, hair and outfits. Every moment is a fleeting, candid glance in passing, never posed. Warm tungsten light, cinematic, photorealistic, 16:9.
```

## 다음 단계 아이디어
- 그래도 공간이 넓게 나오면, **망원 구도의 좁은 비밀통로 공간 이미지**를 새로 만들어 image 1로 넣는다. Seedance가 첫 이미지 구도를 따라가는 성질을 거꾸로 이용하는 방법이다.
- 참고 영상: Goodfellas 코파카바나 장면 (흐름과 스치는 아는 척 참고용, 원테이크라 컷 편집은 참고 불가). Russian Ark (1인칭으로 궁전 복도 파티를 걷는 영화).
