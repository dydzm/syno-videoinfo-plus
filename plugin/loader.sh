#!/bin/sh
# Revised v2: use an absolute path even when DSM invokes bash from another directory.
base=$(CDPATH= cd -P "$(dirname "$0")" && pwd) || exit 1
export PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
export PATH="$PATH:/usr/local/bin:/var/packages/Python3/target/usr/local/bin:/usr/bin:/bin"
for py in python3 /var/packages/Python3/target/usr/local/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
    if "$py" -c 'import sys,json,ssl,urllib.request,argparse;sys.exit(sys.version_info < (3,6))' 2>/dev/null; then
        exec "$py" "$base/main.py" "$@"
    fi
done
echo 'Python 3.6+ required' >&2
exit 1
