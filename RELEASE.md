### Native tests pass but the web upload still fails

Try **UploadCheck.zip** once, unchanged, in Video Station under the name UploadCheck. Remove it immediately if accepted. It uses MovieCheck's exact response logic. On invocation it tries to create private, empty directories in /tmp (up to four in sequential runs). Names contain the path category, executable flag, INFO readability, sample match, language group and a random suffix. No actual path, query text, credentials or network calls.

In a NAS SSH session run `ls -d /tmp/vip022.loc-* 2>/dev/null || echo NO_MARKER`. A marker confirms execution. NO_MARKER may also mean that temporary writes are restricted or isolated. After reviewing the names, remove the probe's empty markers with `sudo -u nobody sh -c 'rmdir /tmp/vip022.loc-*.????????'`. The probe does not modify existing files or package settings.

### 내장 검사는 통과하고 웹 업로드만 실패할 때

**UploadCheck.zip**을 이름 UploadCheck로 한 번만 추가하세요. 성공하면 즉시 삭제하세요. MovieCheck와 같은 응답을 반환하며 실행 시 /tmp에 비공개 빈 폴더를 만듭니다. 폴더 이름에는 경로 유형, 실행 권한, INFO 읽기 가능 여부, 예시 제목 일치 여부, 언어 그룹, 임의의 접미사만 남깁니다. 실제 경로나 검색어, 인증 정보는 저장하지 않습니다.

NAS SSH에서 `ls -d /tmp/vip022.loc-* 2>/dev/null || echo NO_MARKER`를 실행합니다. 폴더가 있으면 호출이 확인됩니다. 없으면 호출 전 실패와 임시 폴더 쓰기 제한·격리 가능성이 모두 있습니다. 확인 후 `sudo -u nobody sh -c 'rmdir /tmp/vip022.loc-*.????????'`로 진단용 빈 폴더만 정리합니다.

For an INFO recognition error, try **MovieCheck.zip** first. Use MovieCheck as the display name. Do not extract or rename the archive. This diagnostic requires neither Python nor a TMDB key. Remove it after testing.

INFO 오류가 발생한 경우 **MovieCheck.zip**을 그대로 선택하고 이름은 MovieCheck로 입력하세요. 검사 후 삭제하세요. 실제 NAS에서의 오류 해결 여부는 확인 중입니다.

Download **VideoInfoPlus-Setup.html** below and open it locally. Enter a personal TMDB v3 key to create your private ZIP. Upload that ZIP unchanged to Video Station. Never post it publicly. **MovieCheck.zip** is only for diagnosing error 1003.

This beta requests metadata in 21 languages and includes an English/Korean installer. Local checks use fixtures. Real NAS compatibility and live TMDB lookups remain unverified.

**한국어** · 아래 VideoInfoPlus-Setup.html을 다운로드해 브라우저에서 열고 개인 TMDB v3 키를 입력하세요. 생성된 ZIP를 Video Station에 등록하세요. 키가 포함된 ZIP는 공유하지 마세요. MovieCheck는 1003 오류 진단 전용입니다.

[English](https://github.com/dydzm/syno-videoinfo-plus#readme) · [한국어](https://github.com/dydzm/syno-videoinfo-plus/blob/main/README.ko.md)
