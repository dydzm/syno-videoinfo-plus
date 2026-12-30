# Video Station 오류 1003 해결 가이드

[English](error-1003.md) · [프로젝트 홈](../README.ko.md)

**기본 TMDB 연결 테스트도 실패하고 AppArmor가 외부 Python 3.11을 차단할 때** 사용하는 비공식 복구 방법입니다. VideoInfo Plus를 설치할 필요는 없습니다.

| 실제 확인한 항목 | 결과 |
| --- | --- |
| NAS와 패키지 | DS718+ · DSM 7.1-42661 Update 4 · Video Station 3.0.7-2512 |
| 복구 전 | 웹에서 기본 TMDB와 플러그인 검사 실패. SSH 내장 검사는 성공 |
| 복구 후 | 기본 TMDB 연결 테스트 성공, 기본 python3는 3.11.13 유지 |

이 사례에서 확인한 범위는 기본 TMDB 연결까지입니다. 서드파티 플러그인 설치와 실제 작품 검색은 별도로 확인하세요.

## 1. 같은 원인인지 확인하기

**Video Station → 설정 → 비디오 정보 플러그인 → The Movie Database → 연결 테스트**를 실행합니다. 성공하면 여기서 멈추세요. 실패하면 DSM 관리자 계정으로 NAS의 SSH 터미널에서 다음을 실행하세요.

```sh
readlink -f /usr/bin/python3
/usr/bin/python3.8 -I -B -V
sudo dmesg | grep -F 'apparmor="DENIED"' | grep -F 'videostation_' | grep -F 'name="/volume1/@appstore/python311/bin/python3.11"' | tail -6
```

다음 세 가지를 모두 확인하세요.

- 첫 줄이 `/volume1/@appstore/python311/bin/python3.11`이고 이 경로를 기본값으로 유지하려 합니다.
- 두 번째 줄에서 DSM의 Python 3.8이 실행됩니다. 확인된 버전은 3.8.12입니다.
- 연결 테스트 직후 새로 생긴 차단 기록에 `operation="exec"`와 `videostation_default_plugin` 또는 `videostation_custom_metadata_plugin`이 보입니다. 오래된 기록인지 헷갈리면 연결 테스트를 한 번 더 실행하고 새 로그가 추가되는지 비교하세요.

**하나라도 다르면 적용을 멈추세요.** 1003은 여러 원인으로 발생합니다. [다른 진단 방법](../README.ko.md#오류-1003-진단)을 확인하세요. 원본 로그에는 API 키가 들어갈 수 있으므로 공개하지 마세요.

이 환경에서 웹 검사기는 플러그인 실행 전에도 Python을 호출할 수 있습니다. SSH에서 같은 계정으로 실행해도 웹 서비스와 AppArmor 정책이 다를 수 있습니다. 아래 작업은 AppArmor를 그대로 두고 내장 검사기와 TMDB의 실행 파일에서 Python 경로를 지정합니다. 지원되는 구버전 VideoInfoPlus도 적용 대상입니다. 0.2.3 실행 파일은 그대로 유지합니다.

## 2. 복사해서 사전 검사하기

[실행할 스크립트](https://github.com/dydzm/syno-videoinfo-plus/blob/2753e5f25ff6e98c79f5607991eba11030dc4c84/tools/vs_python38.py)를 먼저 검토하세요. 아래 블록은 고정된 버전을 내려받아 SHA-256을 확인하고 관리자 권한으로 사전 검사합니다. 임시 파일은 명령이 끝나면 삭제됩니다. `check`는 패키지와 시스템 링크를 바꾸지 않습니다.

```sh
vs38() (
  f=$(mktemp /tmp/vs38.XXXXXXXX) || exit 1
  trap 'rm -f "$f"' EXIT
  curl -fsSL 'https://raw.githubusercontent.com/dydzm/syno-videoinfo-plus/2753e5f25ff6e98c79f5607991eba11030dc4c84/tools/vs_python38.py' -o "$f" || exit 1
  echo "5e4ec62abfe859c1e1700ebfbf5c8710ff7e0e61722e635cb53b3bdde5a71b99  $f" | sha256sum -c - || exit 1
  sudo /usr/bin/python3.8 -I -B "$f" "$1"
)
vs38 check
```

**같은 SSH 창에서 계속하세요.** 재접속했다면 위 블록부터 다시 실행합니다. `vs38`은 이 창에서만 사용하는 함수입니다.

| 출력 | 다음 단계 |
| --- | --- |
| `Default: 3.11 (unchanged)`와 `CHECK OK` | 변경 대상이 있으면 3단계로 진행 |
| 모든 항목이 `already pinned` | 이미 3.8 경로가 지정돼 있습니다. 4단계에서 확인 |
| `Default: 3.8 -> 3.11` | 중단하세요. 이 경우 apply가 시스템 기본 링크도 변경합니다. 이전에 백업한 3.11로 복원하려는 경우에만 진행하세요. |
| `STOP`, 다운로드 오류, 해시 불일치 | 적용하지 마세요. 오류 내용과 환경을 확인하고 검사를 생략하지 마세요. |

## 3. 실행 파일 백업 및 변경

패키지 업데이트를 진행 중이면 끝날 때까지 기다리세요. 아래 명령은 변경 전 파일을 `/root/vs-python38-backups/active`에 백업하고 대상 `loader.sh`가 `/usr/bin/python3.8`을 사용하도록 수정합니다.

```sh
vs38 apply
```

`APPLY OK`가 나왔을 때만 재시작하세요. 백업 충돌이 발생하면 기존 백업을 삭제하지 말고 먼저 변경 이력을 확인하세요.

## 4. 재시작과 확인

재시작 중 재생이 끊길 수 있습니다.

```sh
sudo synopkg restart VideoStation
python3 --version
vs38 check
```

기본 Python이 3.11.x이고 내장 검사기와 TMDB에 `already pinned`가 표시되는지 확인하세요. 1단계의 **연결 테스트**를 다시 실행하고 실제 영화 한 편을 검색하세요. 여전히 실패하면 새 차단 기록과 TMDB 키 유효성을 확인하세요. AppArmor를 끄거나 시스템 링크를 강제로 덮어쓰지 마세요.

## 되돌리기와 업데이트

2단계에서 만든 함수를 사용합니다. 다음 명령은 백업한 실행 파일만 복원합니다. 시스템 기본 Python은 그대로 유지되며 기존 연결 오류가 다시 발생할 수 있습니다.

```sh
vs38 undo && sudo synopkg restart VideoStation
```

패키지 업데이트 후에는 1단계부터 확인하세요. 업데이트로 파일 내용이 바뀌었다면 원복 명령이 덮어쓰기를 거부할 수 있습니다. 이 작업을 위해서만 SSH를 켰다면 마친 뒤 이전 설정으로 돌려놓으세요.
