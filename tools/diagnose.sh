#!/bin/sh
# Paste this entire block in a DSM administrator's SSH terminal.
# Only the inner shell runs the checks, under Video Station's nobody account.
sudo -u nobody /bin/sh -s <<'VIDEOINFO_DIAGNOSTIC'
set -eu
PATH=/usr/bin:/bin:/usr/sbin:/sbin
export PATH
[ "$(id -un)" = nobody ] || { echo 'STOP: expected nobody'; exit 1; }
umask 077
cd /tmp
tester=/var/packages/VideoStation/target/plugins/syno_plugin_tester/loader.sh
echo 'VideoInfo Plus | MovieCheck 0.2.2 | offline'
if [ ! -r "$tester" ]; then
    echo 'TESTER: missing or unreadable'
    exit 2
fi
if [ ! -x "$tester" ]; then
    echo 'TESTER: not executable'
    exit 3
fi
work=$(mktemp -d /tmp/videoinfo.XXXXXXXX) || exit 4
trap 'rm -f "$work/MovieCheck/loader.sh" "$work/MovieCheck/INFO" "$work/called"; rmdir "$work/MovieCheck" "$work"' EXIT
trap 'exit 1' HUP INT TERM
mkdir "$work/MovieCheck"
entry="$work/MovieCheck/loader.sh"
cat > "$work/MovieCheck/INFO" <<'INFO'
{
  "id": "MovieCheck",
  "entry_file": "loader.sh",
  "type": [
    "movie"
  ],
  "test_example": {
    "movie": {
      "title": "Parasite",
      "original_available": "2019-05-30"
    }
  },
  "language": [
    "enu",
    "krn"
  ],
  "version": "0.2.2",
  "description": "Offline movie diagnostic"
}
INFO
input='{"title":"Parasite","original_available":"2019-05-30"}'
for mode in original fixed; do
    cat > "$entry" <<'LOADER'
#!/bin/sh
# Record execution without logging arguments or secrets.
case "$0" in /tmp/videoinfo.*/MovieCheck/loader.sh) ( : > "${0%/*}/../called" ) 2>/dev/null || : ;; esac
LOADER
    if [ "$mode" = original ]; then
        cat >> "$entry" <<'ORIGINAL'
case "$*" in
 *Parasite*) printf '%s\n' '{"success":true,"result":[{"title":"Parasite","original_available":"2019-05-30","summary":"A family finds work in the home of a wealthy couple.","genre":["Drama"],"actor":["Song Kang-ho"],"writer":["Bong Joon Ho","Han Jin-won"],"director":["Bong Joon Ho"]}]}' ;;
 *) printf '%s\n' '{"success":true,"result":[]}' ;;
esac
ORIGINAL
    else
        cat >> "$entry" <<'FIXED'
printf '%s\n' '{"success":true,"result":[{"title":"Parasite","original_available":"2019-05-30","summary":"A family finds work in the home of a wealthy couple.","genre":["Drama"],"actor":["Song Kang-ho"],"writer":["Bong Joon Ho","Han Jin-won"],"director":["Bong Joon Ho"]}]}'
FIXED
    fi
    chmod 700 "$entry"
    direct=$(/bin/bash "$entry" --type movie --lang enu --input "$input" --limit 1 --allowguess false) || direct=''
    case "$direct" in
        *'"title":"Parasite"'*) echo "DIRECT $mode: OK" ;;
        *) echo "DIRECT $mode: FAILED" ;;
    esac
    for lang in enu krn; do
        rm -f "$work/called"
        rc=0
        answer=$("$tester" --type movie --lang "$lang" --input "$input" --limit 1 --path "$entry" --pluginid MovieCheck 2>&1) || rc=$?
        called=unconfirmed
        if [ -e "$work/called" ]; then called=yes; fi
        printf 'TESTER %s %s exit=%s called=%s\n' "$mode" "$lang" "$rc" "$called"
        printf '%s\n' "$answer" | head -c 1000
        echo
    done
done
VIDEOINFO_DIAGNOSTIC
