#!/bin/sh
# Prefer DSM's Python 3.8 without replacing the system python3 link.
case "$0" in
    */*) base=${0%/*} ;;
    *) base=. ;;
esac
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
export PATH="${PATH:-/usr/bin:/bin}:/usr/local/bin:/var/packages/Python3/target/usr/local/bin:/usr/bin:/bin"
for py in /usr/bin/python3.8 /bin/python3.8 python3 /var/packages/Python3/target/usr/local/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
    if "$py" -c 'import sys,json,ssl,urllib.request,argparse;sys.exit(sys.version_info < (3,6))' 2>/dev/null; then
        exec "$py" "$base/main.py" "$@"
    fi
done
echo 'VideoInfo Plus requires Python 3.6+ with SSL and urllib support' >&2
exit 1
