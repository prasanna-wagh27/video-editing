#!/bin/bash
# stills.sh <outdir> <fracs like %.1,%.9> "<w h spp>" shots... : small stills, 4 shots at a time
B=$(dirname "$(readlink -f "$0")"); O=$1; U=$2; R=$3; shift 3; mkdir -p "$O"
one(){ THREADS=1 python3 $B/scenes.py $1 still $O/$1.png $U $R > $O/$1.log 2>&1; grep -E "Error|line [0-9]+, in s" $O/$1.log | grep -v CUEW | sed "s/^/$1 /"; }
export -f one; export B O U R; printf "%s\n" "$@" | xargs -P${P:-3} -I{} bash -c 'one {}'
