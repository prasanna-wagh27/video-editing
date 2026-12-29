#!/bin/bash
# allstills.sh <outdir> <fracs> <w h spp> [shots...]: small stills, 4 at a time, one thread each
O=$1; F=$2; W=$3; H=$4; N=$5; shift 5; mkdir -p $O; S=${@:-$(seq -f s%02g 1 45)}
printf '%s\n' $S | xargs -P 4 -I{} sh -c "THREADS=1 timeout 280 python3 scenes.py {} still $O/{}.png $F $W $H $N > $O/{}.log 2>&1 || echo FAIL {}"
