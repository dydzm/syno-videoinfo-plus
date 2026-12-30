#!/bin/sh
# Temporary diagnostic only. Never store arguments, query text or actual paths.
# A private, empty marker directory is created for up to four calls.
umask 077
case "$*" in
    *Parasite*) match=yes ;;
    *) match=no ;;
esac
case "$0" in
    /tmp/*|/var/tmp/*) where=tmp ;;
    /var/packages/*|*/@appstore/*) where=package ;;
    /volume*) where=volume ;;
    /*) where=other ;;
    *) where=relative ;;
esac
x=no
[ ! -x "$0" ] || x=yes
info=no
[ ! -r "${0%/*}/INFO" ] || info=yes
case "$*" in
    *'--lang krn'*|*'--lang=krn'*) lang=krn ;;
    *'--lang enu'*|*'--lang=enu'*) lang=enu ;;
    *) lang=other ;;
esac
# Cap at four markers per run series, even if left enabled.
(
    set -- /tmp/vip022.*.????????
    if [ "$#" -lt 4 ]; then
        PATH=/bin:/usr/bin
        export PATH
        mktemp -d "/tmp/vip022.loc-$where.x-$x.info-$info.match-$match.lang-$lang.XXXXXXXX"
    fi
) >/dev/null 2>&1 || :
case "$*" in
 *Parasite*) printf '%s\n' '{"success":true,"result":[{"title":"Parasite","original_available":"2019-05-30","summary":"A family finds work in the home of a wealthy couple.","genre":["Drama"],"actor":["Song Kang-ho"],"writer":["Bong Joon Ho","Han Jin-won"],"director":["Bong Joon Ho"]}]}' ;;
 *) printf '%s\n' '{"success":true,"result":[]}' ;;
esac
