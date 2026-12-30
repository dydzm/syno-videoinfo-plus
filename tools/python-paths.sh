#!/bin/sh
# Read-only. No interpreter execution, package edits, log dumps or network calls.
PATH=/usr/bin:/bin:/usr/sbin:/sbin
export PATH
echo '== Python candidates (path -> resolved target) =='
for p in /bin/python3 /usr/bin/python3 /usr/local/bin/python3 \
    /usr/bin/python3.[0-9] /usr/bin/python3.[0-9][0-9] \
    /var/packages/Python3/target/usr/local/bin/python3 \
    /var/packages/python311/target/bin/python3; do
    if [ -L "$p" ] || [ -e "$p" ]; then
        printf '%s -> %s\n' "$p" "$(readlink -f "$p" 2>/dev/null || echo unresolved)"
    fi
done
echo '== Static loader references only (not the live service PATH) =='
for name in syno_plugin_tester syno_themoviedb; do
    f="/var/packages/VideoStation/target/plugins/$name/loader.sh"
    printf '%s: ' "$name"
    if [ ! -r "$f" ]; then echo 'unreadable'; continue; fi
    # Never print complete lines: a local customization could contain a key.
    awk '
    /^[[:space:]]*#/ {next}
    /PATH=/ {path=1}
    {
        while (match($0, /[[:alnum:]_.\/-]*python3([.][0-9]+)?/)) {
            token=substr($0,RSTART,RLENGTH)
            if (token ~ /^(\/(usr\/)?(local\/)?bin\/)?python3([.][0-9]+)?$/)
                refs[token]=1
            else other=1
            $0=substr($0,RSTART+RLENGTH)
        }
    }
    END {
        printf "PATH_assignment=%s python_refs=", path ? "yes":"no"
        for (key in refs) printf "%s ",key
        if (other) printf "[other] "
        print ""
    }' "$f"
done
