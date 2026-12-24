#!/bin/zsh
# Pictures of a book's PDF pages for the reader: <slug>/p/NNN.webp.   usage: build_pages.sh <slug> <book.pdf>
set -e
H=${0:A:h}; T=$(mktemp -d); swiftc -O $H/pages.swift -o $T/pages; mkdir $T/png; mkdir -p $H/$1/p
trap "rm -r $T" EXIT
$T/pages "$2" $T/png 1300
/opt/anaconda3/bin/python - $T/png $H/$1/p <<'P'
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
def f(p): Image.open(p).convert('RGB').save(os.path.join(sys.argv[2], os.path.basename(p)[:3] + '.webp'), quality=72, method=4)
with ThreadPoolExecutor(6) as e: list(e.map(f, sorted(glob.glob(sys.argv[1] + '/*.png'))))
P
