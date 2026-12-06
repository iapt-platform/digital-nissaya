#!/bin/bash
# OCR nissaya-app 截图（缅文）→ work/ocr/<子目录>/<名>.txt
cd "$(dirname "$0")/.."
find nissaya-app -name '*.png' -print0 | while IFS= read -r -d '' f; do
  out="work/ocr/${f#nissaya-app/}"; out="${out%.png}.txt"
  [ -s "$out" ] && continue
  mkdir -p "$(dirname "$out")"
  printf '%s\0%s\0' "$f" "$out"
done | xargs -0 -n2 -P2 sh -c 'OMP_THREAD_LIMIT=1 tesseract "$0" - -l mya 2>/dev/null > "$1"'
echo OCR_DONE; find work/ocr -name '*.txt' | wc -l
