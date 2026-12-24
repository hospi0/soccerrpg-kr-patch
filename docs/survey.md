# 축구 RPG(일본대표팀 감독이 되자!, 세가 새턴 일본판) 한글화 기록

## 원본
- 트랙 1 = MODE1/2352 178,017섹터, 원본md5 56A29C2D0D8569E38229C87011CE8FDE. 트랙 2 = 오디오.
- 대사 `*.FDT` 30개: 쪽마다 자기 글꼴(128B/자)을 들고 있음 → 쪽 자리·파일 크기 그대로 다시 만듦(`tools/fdt.py`·`build_fdt.py`·`laydlg.py`).
- 메뉴 글: `FBAPIxx.PAK`(워드 LZSS, `tools/lzw.py`) 안. 글꼴 S(SPRFONT)·B(그림 파일마다 사본)·반각.
- LZ 머리 = 0x80000000|(워드 수-1). CMB = 2048 경계마다 [u32 목적지][LZ] (`tools/cmb.py`).
- 그림 묶음 표 `tools/sprtab.py`, 등록부 `tools/gfx.py`. 선수 이름 DEF.DAT(`build_def.py`).

## 빌드 순서
1. `python tools/glyph.py` (글자 칸 배정, `trans/glyph.json` — 첫 배포 뒤 순서 고정)
2. `build_font.py` → `build_menu.py` → `check_menu.py` → `build_def.py` → `build_fdt.py`
3. `build_gfx.py` (그림 글자: `trans/gfx_spec.py` + `special.py`, 사본은 원본 바이트로 찾아 전부 바꿈) → work/fin
4. `build_disc.py` (제자리 쓰기·EDC/ECC·되읽기 검산) → work/T1_kr.bin
5. `make_dist.py`

## 함정
- B 글꼴의 전각 칸 수가 파일마다 다름: 635 / ITEM 630 / KANMAKE·SAVELOAD 625. 그 뒤에 반각 글꼴이 이어지므로 상수로 두면 이름이 깨진다.
- 이름(반각)에 쓸 수 있는 음절은 161자(`tools/sylset.py`, 순서 변경 금지). 대사 속 선수 이름은 이 이름표에 맞춘다(`work/qa.py` 이름 대조).
- `glyph.json` 에 이미 있는 글자를 BASE 로 옮기면 칸이 겹치지만 해는 없음.
- TONAMENT.CMB@2000 은 여유가 약 490B 뿐 → 글자 가장자리 단계를 줄여(amp) 넣음.

## 손대지 않은 것
- 시합 실황 음성(JKPCM.CPC), 스태프 롤, 저작권 문구, 영문 그림(세계 지도 바다 이름 등).
- 동영상 MOV1~3 은 대사 없음(받아쓰기로 확인).

## 배포
- v0.9 (2026-12-23): 패치md5 D56968E0E73585A9E7DFB5014BF05237, zip md5 9B8C83EBDAAB7628B9A7574D35693A10. 실기 확인 대기.

## 2판 (2026-12-23, 하스피 할일 폴더)
- 옵션 설명 깨짐 = 표 밑자리 주소가 첫 글 주소와 같은데 첫 글을 옮기며 밑자리까지 옮김(05·0C·0F·11 묶음 전부 해당). `build_menu.py` 가 밑자리 글과 참조 없는 글이 뒤따르는 글을 원래 자리에 못박고, `check_menu.py` 가 밑자리 주소 이동을 잡는다.
- 대사가 창 밖으로 나감 = 창은 첫 쪽 크기로 열린 채 이어지는 쪽까지 간다. 원본 5,770쪽은 이어지는 쪽끼리 폭·높이가 모두 같다 → `build_fdt.py` 가 묶음 단위로 폭·높이를 하나로 맞춤(검사 `work/chkbox.py`: 10,494쪽 다름 0).
- 단추 찌꺼기 = 판 지우기를 `draw.py` 의 plate(같은 바탕끼리 겹치기)·edge·lr·alpha 로 바꿈. 묶음별 설정은 `trans/gfx_spec.py`.
- 패치md5 6B85E33FBA20F87354087C247EF399A3, zip md5 4AEEEBC26DB0FE61177CB5E48B1A8F11. F: 같은 판, 실기 확인 대기.

## 3판 (2026-12-23, 선수 목록 이름이 빈칸)
- 원인 = 게임은 선수 이름을 이름표 맨 앞(0xa200)부터 끝 표시(FFFF)를 세어 번호로 찾는다. 구역마다 남는 자리를 FFFF 로 채우면 빈 이름으로 세어져 번호가 밀린다.
- `build_def.py` 가 구역 사이를 빈틈 없이 붙이고 위치표(0xa104~)를 새 시작으로 고친다. 두 방식(맨 앞부터 세기·위치표) 모두 1,378명 일치 검사.
- 패치md5 55817B5784D820A0517885D052940FA2, zip md5 A09DE4C3EBD89F702A5E80C47D34A835. F: 같은 판, 실기 확인 대기.

## 4판 (2026-12-24, 하스피 제보 3건)
- 멤버 화면 깨진 글 = FBAPI49 3828·3aec·3eac·4204 가 0 채움 표 바로 뒤에 붙어 추출에서 빠졌음 → `trans/menu/add.txt`. FBAPI05 278ea «종료»도 같음.
- 단추·년월주 찌꺼기 = `draw.py` 의 새 방식 `grain`(바탕색 번호만으로 판을 새로 그림), `special.py` 년월주 상자는 y=1 부터. 전/후 = `미리보기/af_*.png`.
- 초록 설명 창(0x06081380, 한 줄 16칸)은 빈칸도 한 칸 폭이라 넘침 → `build_menu.py` asm_help 로 반 칸. 그래도 넘는 문장 12개는 `trans/menu/short.txt`.
- `asm_isvis` 의 FFFD 상수 읽는 자리가 틀렸던 것(0xd305→0xd306) 고침.
- 검산: check_menu 3,190 다름 0 · 글자 번호 밀림 0(새 글자 «냅»만 뒤에) · 새 명령 흉내 통과.
- 남은 확인: 실기(멤버 화면, 국가 정보, 스케줄).
- 패치md5 B20D21CEAEF589B63F38C806E55BDC42, zip md5 44A7C370A62519B9A7503EA3A1C1162A. F: 같은 판, 실기 확인 대기.
