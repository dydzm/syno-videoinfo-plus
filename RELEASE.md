## Install or update

Download **VideoInfoPlus-Setup.html** from Assets, open it locally, and enter your personal TMDB v3 key. Upload the generated **VideoInfoPlus.zip** under Video Station → Settings → Video Info Plugin. If the same ID is already installed, generate the new ZIP first, keep your previous installer and key available, then remove only the old VideoInfoPlus entry before adding the new one. Keep the generated ZIP private.

The plugin tries DSM Python 3.8 first and falls back if it is missing or cannot load the required modules. It leaves the system Python link and AppArmor settings unchanged. The built-in Video Station tester runs separately. [Error 1003 troubleshooting](https://github.com/dydzm/syno-videoinfo-plus/blob/main/docs/error-1003.md)

## 설치 및 업데이트

아래 **VideoInfoPlus-Setup.html**을 내려받고 브라우저에서 열어 개인 TMDB v3 키를 입력하세요. 생성한 **VideoInfoPlus.zip**을 Video Station → 설정 → 비디오 정보 플러그인에 등록하세요. 같은 ID가 이미 등록돼 있으면 새 ZIP을 먼저 만들고 기존 설치 도구와 키를 확보한 뒤 이전 VideoInfoPlus 항목만 삭제하고 다시 추가하세요. 개인 ZIP에는 키가 포함되므로 공유하지 마세요.

플러그인이 DSM Python 3.8을 우선 사용합니다. 해당 경로를 쓸 수 없거나 필수 모듈이 없으면 다른 Python을 찾습니다. 시스템 기본 Python과 AppArmor 설정은 변경하지 않습니다. [내장 검사기 오류 1003 해결 방법](https://github.com/dydzm/syno-videoinfo-plus/blob/main/docs/error-1003.ko.md)

MovieCheck.zip and UploadCheck.zip are optional diagnostics. 두 진단용 ZIP은 일반 설치에 필요하지 않습니다.
