#!/bin/bash
# PPTX → PDF(UNO) → 쪽별 PNG 미리보기
set -e
f="$1"; d=$(dirname "$f"); b=$(basename "$f" .pptx)
timeout 120 python3 "$(dirname "$0")/topdf.py" "$f" "$d/$b.pdf"
rm -f "$d"/prev_"$b"*
pdftoppm -r ${2:-110} -png "$d/$b.pdf" "$d/prev_$b"
ls "$d"/prev_"$b"*
