#!/bin/bash
# stills.sh <outdir> <fracs> "<w h spp>" shots... : small stills, 4 shots at a time
B=$(dirname "$(readlink -f "$0")"); O=$1; U=$2; R=$3; shift 3; mkdir -p $O
one(){ s=$1; THREADS=1 python3 $B/scenes.py $s still $O/$s.png $U $R 2>&1 | grep -vE "^$|Fra:|Saved|CUEW|FBX" > $O/$s.log; grep -E "Error" $O/$s.log | sed "s/^/$s /"; }
export -f one; export B O U R; printf "%s\n" "$@" | xargs -P4 -I{} bash -c 'one {}'
