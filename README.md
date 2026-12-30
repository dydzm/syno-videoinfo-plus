# VideoKR · Synology Video Station

한국어 영화·드라마·회차 정보를 TMDB에서 찾는 비공식 플러그인입니다. DS video에 연결된 NAS의 Video Station에서 설치합니다. **0.1.0 베타**는 3.0.7-2512에서 보고된 오류 1003을 조사하기 위한 버전입니다. NAS 실기 호환성과 실시간 검색은 검증 중입니다.

## 설치

1. [Releases](../../releases)에서 **VideoKR-Setup.html**을 다운로드해 컴퓨터 브라우저에서 엽니다. 소스 ZIP은 설치 파일이 아닙니다. 릴리스가 없으면 아래 빌드 명령을 실행합니다.
2. [TMDB 설정](https://www.themoviedb.org/settings/api)에서 개인용 v3 API 키를 발급받아 입력합니다. 키 형식만 로컬에서 검사합니다.
3. 생성된 **org.wovex.VideoKR.tar**를 이름 변경이나 압축 해제 없이 Video Station → 설정 → 비디오 정보 플러그인 → 추가에서 선택합니다. 표시 이름은 VideoKR로 지정하세요.
4. 라이브러리 언어를 한국어로 지정하고 실제 작품을 검색합니다. 설치 및 연결 검사는 내장 샘플만 사용하므로 키와 네트워크는 이 단계에서 확인해야 합니다.

서버에는 Python 3.6 이상과 HTTPS 지원이 필요합니다. 포트 5125를 사용하지 않습니다. **개인 TAR와 설치된 main.py에는 API 키가 평문으로 들어 있습니다.** 신뢰하는 NAS에서만 사용하고 설치 후 개인 TAR를 삭제하세요. 키가 노출되면 교체하세요. 검색 시 TMDB에 작품명, 언어, 연도 또는 시즌·회차와 키가 전송됩니다. 영상 파일을 읽거나 전송하지 않습니다. 업데이트할 때도 새 HTML로 개인 TAR를 다시 만드세요.

## 오류 1003 진단

- 같은 추가 화면에서 **org.wovex.MovieCheck.tar**를 MovieCheck 이름으로 추가합니다. 이 파일은 오프라인 영화 예시 한 건만 제공하며 Python과 네트워크를 사용하지 않습니다. 검사 후 삭제하세요.
- 진단용만 성공하면 Python 3 실행 경로, 표준 라이브러리와 TV 회차 응답 처리를 확인합니다. 두 파일 모두 실패하면 설치 권한과 Video Station 플러그인 실행 환경을 확인합니다. 결과 하나만으로 원인을 확정할 수 없습니다.
- 브라우저 개발자 도구의 Network → Fetch/XHR에서 업로드 요청의 Response를 확인합니다. 이슈에는 DSM 버전, NAS 모델, Video Station 버전, 진단 결과와 오류 코드·메시지만 포함하세요. 개인 TAR, API 키, HAR, 쿠키, 세션 ID를 공유하지 마세요.
- Video Station 자체를 설치하거나 복구하는 프로그램은 아닙니다. [Synology 플러그인 가이드](https://download.synology.com/download/Document/Software/DeveloperGuide/Package/VideoStation/All/enu/Synology_Video_Station_API_enu.pdf)

## Build and release

Run from the repository root with Python 3.9+ and Node 20+.

```sh
python3 build.py
python3 test.py
node test-setup.cjs
```

Only the offline HTML installer and shell diagnostic in `dist/` are public assets. Update VERSION, plugin/INFO and CHANGELOG.md together. Push a matching vX.Y.Z tag for a GitHub Actions prerelease. Review the artifacts before promoting a stable release. Tests use local fixtures and mocked TMDB responses.

## English

Download VideoKR-Setup.html from Releases. Open it locally and enter a personal TMDB v3 API key. Add the resulting private TAR to Video Station under Settings → Video Info Plugin. Keep its filename unchanged and delete the local TAR after installation. Never share the generated TAR. Test a real search after installation. MovieCheck is a separate shell-only diagnostic for upload error 1003. Remove it after testing. No NAS hardware verification yet.

## Credits

Inspired by [C5H12O5/syno-videoinfo-plugin v1.3.8](https://github.com/C5H12O5/syno-videoinfo-plugin/tree/v1.3.8). This independent Apache-2.0 project focuses on TMDB. The original multi-source configuration server is not included.

This product uses the TMDB API but is not endorsed or certified by TMDB. Follow [TMDB terms](https://www.themoviedb.org/api-terms-of-use) for your use case. Not affiliated with Synology.
