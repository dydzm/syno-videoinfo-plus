# VideoInfo Plus · Synology Video Station

21개 언어로 영화·드라마·회차 정보를 TMDB에서 찾는 비공식 플러그인입니다. DS video에 연결된 NAS의 Video Station에서 설치합니다. **0.2.2 베타**는 3.0.7-2512에서 보고된 오류 1003을 조사하기 위한 버전입니다. NAS 실기 호환성과 실시간 검색은 검증 중입니다.

## 설치

1. [Releases](https://github.com/dydzm/syno-videoinfo-plus/releases)에서 **VideoInfoPlus-Setup.html**을 다운로드해 컴퓨터 브라우저에서 엽니다. 소스 ZIP은 설치 파일이 아닙니다. 릴리스가 없으면 아래 빌드 명령을 실행합니다.
2. [TMDB 설정](https://www.themoviedb.org/settings/api)에서 개인용 v3 API 키를 발급받아 입력합니다. 키 형식만 로컬에서 검사합니다.
3. 생성된 **VideoInfoPlus.zip**를 이름 변경이나 압축 해제 없이 Video Station → 설정 → 비디오 정보 플러그인 → 추가에서 선택합니다. 표시 이름은 VideoInfoPlus로 지정하세요.
4. 라이브러리 언어를 원하는 언어로 지정하고 실제 작품을 검색합니다. 설치 및 연결 검사는 내장 샘플만 사용하므로 키와 네트워크는 이 단계에서 확인해야 합니다.

서버에는 Python 3.6 이상과 HTTPS 지원이 필요합니다. 포트 5125를 사용하지 않습니다. **개인 ZIP와 설치된 main.py에는 API 키가 평문으로 들어 있습니다.** 신뢰하는 NAS에서만 사용하고 설치 후 개인 ZIP를 삭제하세요. 키가 노출되면 교체하세요. 검색 시 TMDB에 작품명, 언어, 연도 또는 시즌·회차와 키가 전송됩니다. 영상 파일을 읽거나 전송하지 않습니다. 업데이트할 때도 새 HTML로 개인 ZIP를 다시 만드세요.

## 오류 1003 진단

기본 TMDB도 실패하면 업로드 시각과 AppArmor 차단 시각을 대조하세요. 셸 전용 ZIP을 검사할 때도 NAS 내장 검사기가 Python을 사용할 수 있습니다. 앞선 SSH 진단은 PATH를 /usr/bin부터 지정하며 웹 서비스의 AppArmor 프로필을 재현하지 않습니다. [Python 경로 확인](tools/python-paths.sh)은 Python을 실행하지 않고 링크 대상과 실행 스크립트의 정적 참조만 표시합니다. API 키가 포함될 수 있는 원본 로그는 공유하지 마세요. AppArmor를 끄거나 시스템 링크를 변경하지 마세요.

- 같은 추가 화면에서 **MovieCheck.zip**를 MovieCheck 이름으로 추가합니다. 이 파일은 오프라인 영화 예시 한 건만 제공하며 Python과 네트워크를 사용하지 않습니다. 검사 후 삭제하세요.
- 진단용만 성공하면 Python 3 실행 경로, 표준 라이브러리와 TV 회차 응답 처리를 확인합니다. 두 파일 모두 실패하면 설치 권한과 Video Station 플러그인 실행 환경을 확인합니다. 결과 하나만으로 원인을 확정할 수 없습니다.
- 브라우저 개발자 도구의 Network → Fetch/XHR에서 업로드 요청의 Response를 확인합니다. 이슈에는 DSM 버전, NAS 모델, Video Station 버전, 진단 결과와 오류 코드·메시지만 포함하세요. 개인 ZIP, API 키, HAR, 쿠키, 세션 ID를 공유하지 마세요.
- Video Station 자체를 설치하거나 복구하는 프로그램은 아닙니다. [Synology 플러그인 가이드](https://download.synology.com/download/Document/Software/DeveloperGuide/Package/VideoStation/All/enu/Synology_Video_Station_API_enu.pdf)

### MovieCheck도 1003으로 실패하면

[diagnose.sh](tools/diagnose.sh) 내용을 확인한 뒤 DSM 관리자 계정의 SSH 터미널에 전체를 붙여 넣습니다. sudo로 nobody 권한에서 임시 파일을 만들어 직접 실행과 NAS 내장 검사기를 비교하고 정리합니다. 설치, 네트워크 요청, API 키, Python은 필요 없습니다.

- original은 제목을 검사하고 fixed는 입력과 관계없이 같은 예시를 반환합니다.
- called=yes는 실행 기록이 남았다는 뜻입니다. unconfirmed는 기록 권한이 없는 경우에도 나타날 수 있습니다. 종료 코드와 검사기의 JSON 응답을 함께 확인하세요.
- 임시 경로와 실제 업로드 경로의 권한이 다를 수 있습니다. 개인정보를 지운 후 DIRECT, TESTER와 바로 아래 오류 메시지만 공유하세요.

### 내장 검사는 통과하고 웹 업로드만 실패할 때

**UploadCheck.zip**을 이름 UploadCheck로 한 번만 추가하세요. 성공하면 즉시 삭제하세요. MovieCheck와 같은 응답을 반환하며 실행 시 /tmp에 비공개 빈 폴더를 만듭니다. 폴더 이름에는 경로 유형, 실행 권한, INFO 읽기 가능 여부, 예시 제목 일치 여부, 언어 그룹, 임의의 접미사만 남깁니다. 실제 경로나 검색어, 인증 정보는 저장하지 않습니다.

NAS SSH에서 `ls -d /tmp/vip022.loc-* 2>/dev/null || echo NO_MARKER`를 실행합니다. 폴더가 있으면 호출이 확인됩니다. 없으면 호출 전 실패와 임시 폴더 쓰기 제한·격리 가능성이 모두 있습니다. 확인 후 `sudo -u nobody sh -c 'rmdir /tmp/vip022.loc-*.????????'`로 진단용 빈 폴더만 정리합니다.

[English · Build and release](README.md)

## DSM 7.1 기본 Python 링크를 변경했던 경우에만 사용

[vs_python38.py](tools/vs_python38.py)는 이전 기본값이 /volume1/@appstore/python311/bin/python3.11이고 DSM의 Python 3.8이 남아 있는 환경을 위한 별도 도구입니다. 기본 링크를 복원하면 python3를 호출하는 다른 작업에도 영향을 줍니다. 일반 플러그인 설치에는 필요하지 않습니다.

관리자 권한으로 실행하기 전에 코드를 검토하세요. `sudo /usr/bin/python3.8 -I -B vs_python38.py check`로 먼저 검사합니다. CHECK OK 확인 후 apply를 사용하면 지원되는 검사기와 TMDB, 설치된 VideoInfoPlus의 실행 파일을 백업하고 Python 3.8로 지정한 후, 확인된 이전 3.11 기본 링크를 복구합니다. 백업 위치는 /root/vs-python38-backups입니다. undo는 실행 파일만 복원합니다. AppArmor 설정은 바꾸지 않습니다. 패키지 업데이트 시 수정이 사라질 수 있으므로 실제 검색 동작을 확인하세요.
