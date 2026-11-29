#!/usr/bin/env bash
# Build every edition of Volume 1 and copy it into docs/ (the GitHub Pages site).
set -euo pipefail
cd "$(dirname "$0")"
SITE=../../docs/llm-foundations
mkdir -p "$SITE"
( cd book && python build.py --strict && python build.py --strict --print && python build_web.py )
cp book/out/web/index.html "$SITE/index.html"
cp book/out/LLM_Foundations_for_Agent_Builders.pdf book/out/LLM_Foundations_for_Agent_Builders_PRINT.pdf "$SITE/"
rm -f "$SITE/LLM_Foundations_tested_code.zip"
( cd code && zip -qj "../$SITE/LLM_Foundations_tested_code.zip" c*.py test_c14_client.py pytest.ini requirements.txt )
echo "Volume 1 published to docs/llm-foundations/"
