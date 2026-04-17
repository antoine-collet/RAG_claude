#!/usr/bin/env bash
set -euo pipefail

DATA_DIR="${EBM_NLP_DIR:-/workspace/data/ebm_nlp}"
mkdir -p "$(dirname "$DATA_DIR")"

if [[ -d "$DATA_DIR/documents" ]]; then
  echo "EBM-NLP already present at $DATA_DIR"
  exit 0
fi

URL="https://github.com/bepnye/EBM-NLP/raw/master/ebm_nlp_2_00.tar.gz"
TMP=$(mktemp -d)
echo "Downloading EBM-NLP to $TMP ..."
curl -fL "$URL" -o "$TMP/ebm_nlp.tar.gz"

echo "Extracting ..."
mkdir -p "$DATA_DIR"
tar -xzf "$TMP/ebm_nlp.tar.gz" -C "$DATA_DIR" --strip-components=1
rm -rf "$TMP"
echo "Done: $DATA_DIR"
ls -la "$DATA_DIR"
