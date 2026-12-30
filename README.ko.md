# VideoInfo Plus · Synology Video Station

21개 언어로 영화·드라마·회차 정보를 TMDB에서 찾는 비공식 플러그인입니다. DS video에 연결된 NAS의 Video Station에서 설치합니다. **v0.2.3**은 `/usr/bin/python3.8`과 `/bin/python3.8`을 먼저 시도하고, 사용할 수 없으면 다른 Python을 찾습니다. 시스템 기본값은 그대로 유지합니다. 업데이트할 때는 [새 설치 도구](https://github.com/dydzm/syno-videoinfo-plus/releases/latest/download/VideoInfoPlus-Setup.html)로 개인 ZIP을 다시 만드세요. NAS 실기 호환성과 실시간 검색은 검증 중입니다.

> **기본 TMDB 연결 테스트가 실패하나요?** [오류 1003 해결 가이드 · 기본 Python 3.11 유지](docs/error-1003.ko.md) · [English](docs/error-1003.md)
>
> DS718+와 DSM 7.1 환경에서 기본 TMDB 연결 성공을 확인했습니다. 적용 전 AppArmor 차단 기록부터 확인하세요.

<details>
<summary><strong>오류 1003 · SSH에서 curl로 진단하고 복구하기</strong></summary>

**기본 TMDB 연결 테스트가 성공하면 이 단계는 건너뛰세요.** 아래 절차는 DSM 7.1에서 AppArmor가 별도 설치된 Python 3.11을 차단할 때만 사용합니다. VideoInfo Plus 설치는 필요 없습니다.

**1. 원인 확인** — Video Station → 설정 → 비디오 정보 플러그인 → The Movie Database → 연결 테스트가 실패한 직후 관리자 SSH에서 실행하세요.

```sh
readlink -f /usr/bin/python3
/usr/bin/python3.8 -I -B -V
sudo dmesg | grep -F 'apparmor="DENIED"' | grep -F 'videostation_' | grep -F 'name="/volume1/@appstore/python311/bin/python3.11"' | tail -6
```

기본 경로가 `/volume1/@appstore/python311/bin/python3.11`이고, Python 3.8이 실행되며, 방금 발생한 로그에 `operation="exec"` 차단이 있을 때만 진행하세요. 하나라도 다르면 [다른 원인 확인](#오류-1003-진단)으로 이동하세요.

**2. 사전 검사** — [스크립트](https://github.com/dydzm/syno-videoinfo-plus/blob/2753e5f25ff6e98c79f5607991eba11030dc4c84/tools/vs_python38.py)를 검토한 뒤 아래 블록 전체를 복사하세요. 고정 버전을 내려받아 SHA-256을 확인한 후 sudo로 검사합니다. 이 단계에서는 패키지 파일과 기본 링크를 변경하지 않습니다.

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

**3. 적용** — 같은 SSH 창에서 `Default: 3.11 (unchanged)`와 `CHECK OK`가 모두 나오고 변경할 항목이 있을 때만 실행하세요. `STOP`, 해시 오류 또는 기본값 변경 표시가 나오면 [상세 가이드](docs/error-1003.ko.md)를 확인하세요.

```sh
vs38 apply
```

**4. 확인** — `APPLY OK` 후에만 재시작하세요. 재생이 잠시 중단될 수 있습니다.

```sh
sudo synopkg restart VideoStation
python3 --version
vs38 check
```

기본 Python이 3.11.x이고 내장 검사기와 TMDB가 `already pinned`인지 확인한 뒤 연결 테스트를 반복하세요.

**원복이 필요할 때만** — 재접속했다면 먼저 2번을 다시 실행하세요. 아래 명령은 백업된 실행 파일만 복원하고 기본 Python은 유지합니다.

```sh
vs38 undo && sudo synopkg restart VideoStation
```

</details>

## 설치

1. [Releases](https://github.com/dydzm/syno-videoinfo-plus/releases)에서 **VideoInfoPlus-Setup.html**을 다운로드해 컴퓨터 브라우저에서 엽니다. 소스 ZIP은 설치 파일이 아닙니다. 릴리스가 없으면 아래 빌드 명령을 실행합니다.
2. [TMDB 설정](https://www.themoviedb.org/settings/api)에서 개인용 v3 API 키를 발급받아 입력합니다. 키 형식만 로컬에서 검사합니다.
3. 생성된 **VideoInfoPlus.zip**를 이름 변경이나 압축 해제 없이 Video Station → 설정 → 비디오 정보 플러그인 → 추가에서 선택합니다. 표시 이름은 VideoInfoPlus로 지정하세요.
4. 라이브러리 언어를 원하는 언어로 지정하고 실제 작품을 검색합니다. 설치 및 연결 검사는 내장 샘플만 사용하므로 키와 네트워크는 이 단계에서 확인해야 합니다.

서버에는 Python 3.6 이상과 HTTPS 지원이 필요합니다. 포트 5125를 사용하지 않습니다. **개인 ZIP과 설치된 main.py에는 API 키가 평문으로 들어 있습니다.** 신뢰하는 NAS에서만 사용하고 설치 후 개인 ZIP을 삭제하세요. 키가 노출되면 교체하세요. 검색 시 TMDB에 작품명, 언어, 연도 또는 시즌·회차와 키가 전송됩니다. 영상 파일을 읽거나 전송하지 않습니다. 업데이트할 때도 새 HTML로 개인 ZIP을 다시 만드세요.

## 오류 1003 진단

기본 TMDB도 실패하면 업로드 시각과 AppArmor 차단 시각을 대조하세요. 셸 전용 ZIP을 검사할 때도 NAS 내장 검사기가 Python을 사용할 수 있습니다. 앞선 SSH 진단은 PATH를 /usr/bin부터 지정하며 웹 서비스의 AppArmor 프로필을 재현하지 않습니다. [Python 경로 확인](tools/python-paths.sh)은 Python을 실행하지 않고 링크 대상과 실행 스크립트의 정적 참조만 표시합니다. API 키가 포함될 수 있는 원본 로그는 공유하지 마세요. AppArmor를 끄거나 시스템 링크를 변경하지 마세요.

- 같은 추가 화면에서 **MovieCheck.zip**를 MovieCheck 이름으로 추가합니다. 이 파일은 오프라인 영화 예시 한 건만 제공하며 Python과 네트워크를 사용하지 않습니다. 검사 후 삭제하세요.
- 진단용만 성공하면 Python 3 실행 경로, 표준 라이브러리와 TV 회차 응답 처리를 확인합니다. 두 파일 모두 실패하면 설치 권한과 Video Station 플러그인 실행 환경을 확인합니다. 결과 하나만으로 원인을 확정할 수 없습니다.
- 브라우저 개발자 도구의 Network → Fetch/XHR에서 업로드 요청의 Response를 확인합니다. 이슈에는 DSM 버전, NAS 모델, Video Station 버전, 진단 결과와 오류 코드·메시지만 포함하세요. 개인 ZIP, API 키, HAR, 쿠키, 세션 ID를 공유하지 마세요.
- Video Station 자체를 설치하거나 복구하는 프로그램은 아닙니다. [Synology 플러그인 가이드](https://download.synology.com/download/Document/Software/DeveloperGuide/Package/VideoStation/All/enu/Synology_Video_Station_API_enu.pdf)

### MovieCheck도 1003으로 실패하면

[diagnose.sh](tools/diagnose.sh) 내용을 확인한 뒤 DSM 관리자 계정의 SSH 터미널에 전체를 붙여 넣습니다. sudo로 nobody 권한에서 임시 파일을 만들어 직접 실행과 NAS 내장 검사기를 비교하고 정리합니다. 진단용 셸에는 API 키와 Python이 필요 없지만 내장 검사기는 Python을 사용할 수 있습니다.

- original은 제목을 검사하고 fixed는 입력과 관계없이 같은 예시를 반환합니다.
- called=yes는 실행 기록이 남았다는 뜻입니다. unconfirmed는 기록 권한이 없는 경우에도 나타날 수 있습니다. 종료 코드와 검사기의 JSON 응답을 함께 확인하세요.
- 임시 경로와 실제 업로드 경로의 권한이 다를 수 있습니다. 개인정보를 지운 후 DIRECT, TESTER와 바로 아래 오류 메시지만 공유하세요.

### 내장 검사는 통과하고 웹 업로드만 실패할 때

**UploadCheck.zip**을 이름 UploadCheck로 한 번만 추가하세요. 성공하면 즉시 삭제하세요. MovieCheck와 같은 응답을 반환하며 실행 시 /tmp에 비공개 빈 폴더를 만듭니다. 폴더 이름에는 경로 유형, 실행 권한, INFO 읽기 가능 여부, 예시 제목 일치 여부, 언어 그룹, 임의의 접미사만 남깁니다. 실제 경로나 검색어, 인증 정보는 저장하지 않습니다.

NAS SSH에서 `ls -d /tmp/vip022.loc-* 2>/dev/null || echo NO_MARKER`를 실행합니다. 폴더가 있으면 호출이 확인됩니다. 없으면 호출 전 실패와 임시 폴더 쓰기 제한·격리 가능성이 모두 있습니다. 확인 후 `sudo -u nobody sh -c 'rmdir /tmp/vip022.loc-*.????????'`로 진단용 빈 폴더만 정리합니다.

[English · Build and release](README.md)
