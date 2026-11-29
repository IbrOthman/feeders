#!/bin/bash
# prep.sh <region dir> [scale] [SGAP]  -> parsed.pkl texts.pkl prims.pkl g2.pkl in the region dir
set -e
E=/home/claude/eng; D=$1; K=${2:-1}; cd $D
python3 $E/dxfparse.py net.dxf > prep.log
if [ "$K" != "1" ]; then python3 $E/scaledxf.py parsed.pkl parsed.pkl $K; fi
python3 $E/geom.py
python3 $E/prims.py >> prep.log
SGAP=${3:-0} python3 $E/graph2.py >> prep.log
echo done $D >> prep.log
