# carrotpilot fork

[CarrotPilot](https://github.com/ajouatom/openpilot)의 포크입니다.

## 설치 (comma 4)

- 주소: `installer.comma.ai/whycallme/openpilot` (짧게 `whycallme/openpilot`도 가능)
- comma 4 전원 인가 → 초기 설정 진행 → Wi-Fi 연결 → Custom Software 주소 입력란에 위 주소 입력
- 이 저장소의 기본 브랜치는 `carrot-wip`이며, 설치 시 해당 브랜치가 내려받아집니다.

## 적용 차종

- Genesis GV70 2.5T (2023), HDA1
- 롱컨 개조 없음: 순정 레이더 SCC 사용 (비롱컨, `pcmCruise`)
- `make_spam_button()`의 CANCEL 자동 RES 수정은 이 순정 SCC 조건에서 발생하는 문제를 다룹니다.

## 기준 버전

- 원본 `ajouatom/openpilot` `carrot-wip`의 `da550a80` (2026-12-14, "Hyundai: isolate 2027 GV80 PE firmware, navigation and GNSS support (#627)")에서 분기했습니다.

## 수정한 부분

1. `opendbc_repo/opendbc/car/hyundai/carcontroller.py` — `make_spam_button()`
   - 실물 CANCEL 버튼을 누르는 중이거나 취소 래치(`cruiseCancelState`)가 켜져 있으면 자동 RES 전송을 막습니다.
   - `cruiseCancelState` 필드가 없는 구성에서도 안전하도록 `getattr(CS.out, "cruiseCancelState", False)`를 사용합니다.
2. `opendbc_repo/opendbc/car/hyundai/hyundaicanfd.py` — `create_steering_messages()` (토크 제어 경로)
   - LFA `VALUE64`를 `100`에서 `0`으로 변경해 순정 카메라와 동일하게 맞춥니다.
   - 원본 이슈 #530의 수정(ksp0516 `fix2`, `0bc8f25`)이며, `lfafix` 브랜치의 `3ca5efe6`과 같은 변경입니다.

## 수정한 이유

1. 비롱컨(순정 SCC 사용) 차량에서 CANCEL 버튼을 일시정지 용도로 사용할 때, 순정 SCC가 먼저 꺼지고 openpilot이 `pcmDisable`을 받기 전까지 몇 프레임 동안 `CC.enabled=True`, `cruiseState.enabled=False` 상태가 생깁니다.
   - 이 틈에 자동 RES가 전송되어 순정 SCC가 곧바로 다시 켜지므로, CANCEL을 한 번 눌러도 크루즈가 한 번에 취소되지 않았습니다.
   - `cruiseCancelState`는 버튼을 뗀 시점에 켜지기 때문에, 누르고 있는 동안은 실제 버튼 값(`Buttons.CANCEL`)으로 함께 막아야 합니다.
2. GV80 HDA1 CAN-FD에서 `VALUE64=100`이 LFA 8번 바이트 `0x64`로 송신되어 클러스터/HUD에 "긴급 조향" 경고가 계속 표시됩니다. 순정 카메라는 이 바이트를 `0`으로 유지합니다.
   - 원본 이슈: [ajouatom/openpilot#530](https://github.com/ajouatom/openpilot/issues/530) (ksp0516/openpilot `fix2`, `0bc8f25`)
