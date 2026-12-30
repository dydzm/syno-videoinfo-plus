#!/bin/sh
case "$*" in
 *Parasite*) printf '%s\n' '{"success":true,"result":[{"title":"Parasite","original_available":"2019-05-30","summary":"A family finds work in the home of a wealthy couple.","genre":["Drama"],"actor":["Song Kang-ho"],"writer":["Bong Joon Ho","Han Jin-won"],"director":["Bong Joon Ho"]}]}' ;;
 *) printf '%s\n' '{"success":true,"result":[]}' ;;
esac
