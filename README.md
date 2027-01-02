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

## 디바이스 업데이트 방법

### 원본이 설치된 디바이스를 내 브랜치로 처음 옮길 때
원본이 설치돼 있으면 디바이스의 「저장소 초기화」 메뉴가 `ajouatom/openpilot` 을 가리키므로(0003 이전 코드), 처음 한 번은 아래 중 하나로 옮깁니다.
- **재설치:** 설정에서 소프트웨어 제거 → Custom Software 에 `installer.comma.ai/whycallme/openpilot` 입력 (기본 브랜치 `carrot-wip`). 설정값(`/data/params`)은 보통 유지됩니다.
- **SSH:**
  ```
  cd /data/openpilot
  git remote set-url origin https://github.com/whycallme/openpilot.git
  git fetch origin carrot-wip
  git checkout -B carrot-wip origin/carrot-wip
  sudo reboot
  ```
  디바이스에서 직접 고친 파일은 사라지고, 부팅 후 첫 빌드가 오래 걸립니다.

옮긴 뒤에는 0003 덕분에 「저장소 초기화」가 내 저장소(`whycallme`)를 봅니다.

### 이후 업데이트
- **git pull (웹 Tools의 `git pull`)**: `git reset --hard` 후 `git merge --ff-only` 로 받습니다. 내 브랜치가 앞으로만 쌓였을 때(내 패치만 추가한 일반 커밋 푸시)만 성공합니다.
- **upstream 반영**: 사용자 요청 시 충돌을 먼저 검토(`git merge-tree`)한 뒤 `git merge upstream/carrot-wip` 로 내 브랜치에 병합해 일반 push 합니다. 이력이 누적만 되므로 웹 `git pull`(ff-only)이 그대로 동작합니다.
- 과거 `apply.sh` 재적용(force push) 방식 시절에 어긋난 기기는 웹 Tools 의 **「저장소 초기화」** 로 1회 맞춥니다.

### 호환성
- 0001~0005 는 새 설정 항목을 만들지 않고 설정 파일 구조를 바꾸지 않습니다(0002 는 CAN 바이트 1개, 0003 은 URL 문자열). Carrot assist 쪽 코드는 건드리지 않습니다.
- 다만 디바이스에 설치된 원본 버전이 이 브랜치의 기준 버전과 다르면 버전 간 설정 차이가 있을 수 있으니, 처음 옮긴 뒤 assist 와 설정이 정상인지 확인합니다. (코드 검토 기준이며 디바이스 실측은 아님)

## 수정 기록 (원본 대비) — 수정할 때마다 반드시 여기에 추가

2026-12-23 부터 패치 큐(`mypatches/`)는 폐기하고 일반 커밋+병합으로 관리합니다. 원본 대비 전체 변경은 `git diff upstream/carrot-wip...HEAD`. 아래 번호는 커밋 이력의 구분용입니다.

| 패치 | 종류 | 건드린 원본 파일 | 요약 |
|---|---|---|---|
| 0001 | 원본 수정 | `opendbc_repo/opendbc/car/hyundai/carcontroller.py` | 캔슬 중 자동 RES 차단 (3줄) |
| 0002 | 원본 수정 | `opendbc_repo/opendbc/car/hyundai/hyundaicanfd.py` | LFA VALUE64 100→0 |
| 0003 | 원본 수정 | `openpilot/selfdrive/carrot/` 의 `carrot_man.py`, `recovery/server.py`, `server/features/tools/dispatcher.py`, `web/js/generated/tools.js`, `web/src/features/tools/runtime.js` | `ajouatom/openpilot` → `whycallme/openpilot` |
| 0005 | 원본 수정 3줄 + 테스트 | `opendbc_repo/opendbc/car/hyundai/carcontroller.py` (+ `tests/test_jerk.py`) | 메인(크루즈) 버튼 누름/크루즈 꺼짐 중 자동 RES 차단 |
| 0004 | 원본 수정 13줄(`autoGasTokSpeed`, `CruiseCoastingPercent` 읽기·전달 포함) + 신규 파일 | `openpilot/selfdrive/car/cruise.py` (+ 신규 `coast_resume.py`, `tests/test_coast_resume.py`) | 캔슬 일시중지 후 코스팅 중 자동 크루즈 재개 |

- **2026-12-31 병합:** 원본 `carrot-wip`의 `269756610`까지 반영했습니다. 충돌은 `cruise.py`(양쪽 유지), `dispatcher.py`(`RESET_REMOTE`를 `whycallme`로), `tools.js`(다시 빌드)에서 해결했습니다. 0004 보완으로 `CruiseCoastingPercent`를 `card.py`의 설정 캐시 목록에 넣고, `cruise.py`에 기본값과 가드를 추가했습니다. 실차 미검증.
- **2027-01-02 병합:** 원본 `carrot-wip`의 `3700ce513`까지 반영했습니다. 충돌은 `asset-manifest.json`의 `tools.js` hash 1건이며 병합본의 hash로 다시 계산했습니다. 빌드·실차 미검증.

## 수정한 부분

0. (0005) `opendbc_repo/opendbc/car/hyundai/carcontroller.py` — `make_spam_button()` 의 `CC.enabled` 분기
   - 메인(크루즈) 버튼(`CS.main_buttons[-1]`)을 누르는 중이거나 `cruiseState.available=False` 이면 자동 RES 를 보내지 않습니다. 새 설정·상태 없음.
   - 실차 미검증.

0. (0004) `openpilot/selfdrive/car/cruise.py` + 신규 `openpilot/selfdrive/car/coast_resume.py` — 캔슬 일시중지 코스팅 자동 재개 (`pcmCruise` 전용)
   - `cruise.py` 변경은 13줄: import 1, `__init__` 에 `self.coast_resume = CoastResume()`, 짧은 CANCEL 분기에서 `coast_resume.arm()`, `update()` 에서 재개 판정 훅(재개 시 `_cruise_control(1, ...)` 호출 후 캔슬 래치 해제).
   - 판정 로직은 전부 신규 파일 `coast_resume.py` 에 있고, 숫자 상수 6개(`DEBOUNCE`, `HOLD_C`, `OVERSHOOT_KPH`, `LEAD_SLOWER_KPH`, `LEAD_GAP_S`, `MIN_KPH`)로 튜닝합니다.
   - 재개 조건 (A·B 는 0.2초 유지, C 는 2초 유지; 하나라도 충족): A. 일시중지 중 설정속도 +2km/h 초과로 올라갔다가 설정속도 이하로 복귀 / B. 선행차가 `min(내속도, 설정속도)-2km/h` 보다 느리고 거리가 내 속도 3.5초 이내이며, 내 속도가 `AutoGasTokSpeed`(설정 화면 「오토크루즈: 엑셀톡 시작속도」) 이상일 때만 (기본값 0이면 하한은 30km/h; A 에는 적용 안 함, `cruise.py` 훅에서 `self.autoGasTokSpeed` 전달). C. 내 속도가 `설정속도 × (1 + CruiseCoastingPercent/100)` 이상인 상태가 2초(200프레임) 이상 유지 (설정 「크루즈 코스팅 여유」 1~10%, 0이면 C 꺼짐; AutoGasTokSpeed 하한은 적용 안 함). 이 설정은 원래 롱컨 차량의 플래너 전용이라 순정 롱컨에서는 다른 효과가 없습니다. 재개 후 감속은 순정 SCC 가 저장된 설정속도로 복귀하며 수행(RES 가 현재 속도로 설정해 버리는 차종이 아닌지 실차 확인 필요).
   - (2026-12-24 보완) ① 재개 요청(RES)이 1프레임뿐이라 놓치면 끝나던 문제 → 순정 SCC 가 켜질 때까지 0.5초마다 재전송(`RETRY`). ② 일시중지 중 `VSetDis` 가 0 으로 읽히면 재개가 영구 불가하던 문제 → 크루즈가 켜져 있던 동안의 설정속도를 기억해 대체 사용. ③ `opendbc_repo/.../hyundai/carcontroller.py` `make_spam_button()` 의 `self.activateCruise` 래치가 브레이크·가스를 밟기 전까지 안 풀려 두 번째 재개부터 RES 가 막히던 문제 → 순정 크루즈가 켜지면(`cruiseState.enabled`) 래치 해제(원본 수정 2줄).
   - (2026-12-24 추가) 재개 대기 종료/보류 규칙: ① 메인 버튼을 끄면(`available=False`) 대기 종료 ② 내 속도가 `max(30, min(AutoGasTokSpeed, 설정속도) - 5km/h)` 미만으로 내려가면 대기 종료(`DROP_KPH`) ③ 방향지시등이 켜져 있는 동안은 판정만 보류(대기 유지). `cruise.py` 훅이 `CS.cruiseState.available`, 방향지시등을 추가로 전달합니다.
   - 켜기만 하며 끄지 않습니다. 브레이크·가스·SET/RES/±, 롱프레스 캔슬이면 판정을 해제합니다. 설정속도를 넘은 적이 없으면 A는 작동하지 않습니다.
   - 실차 미검증: 일시중지 중 VSetDis 유지 여부, `speed_from_pcm` 설정, 선행차 감지 지연.

1. `opendbc_repo/opendbc/car/hyundai/carcontroller.py` — `make_spam_button()`
   - 실물 CANCEL 버튼을 누르는 중이거나 취소 래치(`cruiseCancelState`)가 켜져 있으면 자동 RES 전송을 막습니다.
   - `cruiseCancelState` 필드가 없는 구성에서도 안전하도록 `getattr(CS.out, "cruiseCancelState", False)`를 사용합니다.
2. `opendbc_repo/opendbc/car/hyundai/hyundaicanfd.py` — `create_steering_messages()` (토크 제어 경로)
   - LFA `VALUE64`를 `100`에서 `0`으로 변경해 순정 카메라와 동일하게 맞춥니다.
   - 원본 이슈 #530의 수정(ksp0516 `fix2`, `0bc8f25`)이며, `lfafix` 브랜치의 `3ca5efe6`과 같은 변경입니다.

## 수정한 이유

0. (0005) 0001 의 캔슬과 같은 지연 문제: 메인 버튼을 누르면 순정 SCC 는 즉시 꺼지지만 `main_enabled` 토글은 버튼을 뗄 때 일어나고 `wrongCarMode` 로 `CC.enabled` 가 내려가기까지 몇 프레임이 더 걸려, 그 틈에 자동 RES 가 순정 SCC 를 다시 켰습니다.

0. (0004) 롱컨 전제 기능 대신 순정 롱컨(비롱컨)에 맞춘 사용 방식: 내리막에서 CANCEL 로 크루즈를 일시중지하고 코스팅하다가, 속도가 설정속도로 돌아오거나 느린 선행차가 나타나면 자동으로 다시 켭니다. 캔슬은 항상 운전자가 직접 누릅니다.

1. 비롱컨(순정 SCC 사용) 차량에서 CANCEL 버튼을 일시정지 용도로 사용할 때, 순정 SCC가 먼저 꺼지고 openpilot이 `pcmDisable`을 받기 전까지 몇 프레임 동안 `CC.enabled=True`, `cruiseState.enabled=False` 상태가 생깁니다.
   - 이 틈에 자동 RES가 전송되어 순정 SCC가 곧바로 다시 켜지므로, CANCEL을 한 번 눌러도 크루즈가 한 번에 취소되지 않았습니다.
   - `cruiseCancelState`는 버튼을 뗀 시점에 켜지기 때문에, 누르고 있는 동안은 실제 버튼 값(`Buttons.CANCEL`)으로 함께 막아야 합니다.
2. GV80 HDA1 CAN-FD에서 `VALUE64=100`이 LFA 8번 바이트 `0x64`로 송신되어 클러스터/HUD에 "긴급 조향" 경고가 계속 표시됩니다. 순정 카메라는 이 바이트를 `0`으로 유지합니다.
   - 원본 이슈: [ajouatom/openpilot#530](https://github.com/ajouatom/openpilot/issues/530) (ksp0516/openpilot `fix2`, `0bc8f25`)
