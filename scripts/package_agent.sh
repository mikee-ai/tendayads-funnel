#!/usr/bin/env bash
# Package the agent for public download.
#
# CRITICAL: The public package ships ONLY with original code + the
# hand-written doctrine. It does NOT include any extracted course
# documents or video transcripts. The user's local copy keeps those
# in build/extracted/ and build/transcripts/; the public release has
# empty placeholder dirs the end user fills in themselves.

set -euo pipefail

ROOT="/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System/build"
SRC="$ROOT/ai_system"
OUT="$ROOT/site/downloads"
STAGE="$ROOT/.package-stage"
NAME="pmf-agent-latest"

rm -rf "$STAGE"
mkdir -p "$STAGE/$NAME" "$OUT"

# Copy source code, prompts, doctrine, config templates, docs.
# Excludes:
#  - any private/local-only knowledge file (named *_private.md or
#    matching specific course-author filenames)
#  - generated runtime data
#  - user-specific config
rsync -a \
  --exclude '__pycache__' \
  --exclude '.pytest_cache' \
  --exclude '*.pyc' \
  --exclude 'data/' \
  --exclude 'venv/' \
  --exclude 'config/accounts.yaml' \
  --exclude 'config/settings.yaml' \
  --exclude 'config/google_oauth.json' \
  --exclude 'src/knowledge/satya_doctrine.md' \
  --exclude 'src/knowledge/*_private.md' \
  "$SRC/" "$STAGE/$NAME/"

# Empty data dirs (with .gitkeep so they ship in the archive)
mkdir -p "$STAGE/$NAME/data/"{vector_db,sessions,artifacts,screenshots}
touch "$STAGE/$NAME/data/vector_db/.gitkeep"
touch "$STAGE/$NAME/data/sessions/.gitkeep"
touch "$STAGE/$NAME/data/artifacts/.gitkeep"
touch "$STAGE/$NAME/data/screenshots/.gitkeep"

# Empty knowledge dirs for user's own course materials (RAG slot).
mkdir -p "$STAGE/$NAME/private/"{docs,transcripts}
cat > "$STAGE/$NAME/private/README.md" <<'EOF'
# private/ — your own knowledge base

The agent ships with a hand-written doctrine (src/knowledge/) that
encodes the operating principles. If you own course materials,
playbooks, or notes you'd like the agent to also draw on, drop
markdown files here:

    private/docs/         supporting documents you've authored / own
    private/transcripts/  transcripts of recordings you own

Then rebuild the RAG index:

    python -m src.rag.index --rebuild

The agent will search across these alongside its built-in doctrine.

Nothing in this directory is shipped publicly. It's read-only to the
agent and never logged outside data/sessions/.
EOF

# MIT license (you own the code; this is your code, not the course's IP).
cat > "$STAGE/$NAME/LICENSE" <<'EOF'
MIT License

Copyright (c) 2026 Mikee

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF

# install.sh convenience wrapper
cat > "$STAGE/$NAME/install.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
echo "== PMF Agent installer =="
echo "Checking system deps..."
for bin in python3 chromium xdotool scrot ffmpeg; do
  if ! command -v "$bin" >/dev/null 2>&1; then
    echo "  ! missing: $bin   (install via your package manager)"
    missing=1
  fi
done
[ "${missing:-0}" = "1" ] && exit 1

echo "Creating venv..."
python3 -m venv venv
. venv/bin/activate

echo "Installing Python deps..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Copying example configs..."
[ -f config/settings.yaml ] || cp config/settings.example.yaml config/settings.yaml
[ -f config/accounts.yaml ] || cp config/accounts.example.yaml config/accounts.yaml

echo
echo "Done. Next steps:"
echo "  1) Edit config/accounts.yaml (Anthropic key, Meta IDs, etc.)"
echo "  2) export ANTHROPIC_API_KEY=...  (or set in accounts.yaml)"
echo "  3) source venv/bin/activate"
echo "  4) python -m src.cli.main init"
echo "  5) python -m src.cli.main coach"
EOF
chmod +x "$STAGE/$NAME/install.sh"

# Sanity check: make sure we did NOT include any third-party course
# transcripts, extracted docs, or the private doctrine file.
if find "$STAGE/$NAME" \( -path '*/extracted/*' -o -path '*/transcripts/*.txt' -o -path '*/transcripts/*.vtt' -o -name 'satya_doctrine.md' -o -name '*_private.md' \) 2>/dev/null | grep -q .; then
  echo "ERROR: private or third-party material leaked into the package staging."
  find "$STAGE/$NAME" \( -path '*/extracted/*' -o -path '*/transcripts/*.txt' -o -path '*/transcripts/*.vtt' -o -name 'satya_doctrine.md' -o -name '*_private.md' \)
  exit 1
fi

# Confirm the public doctrine IS present.
if [ ! -f "$STAGE/$NAME/src/knowledge/operating_doctrine.md" ]; then
  echo "ERROR: public operating_doctrine.md missing from package."
  exit 1
fi

# Archive
cd "$STAGE"
rm -f "$OUT/$NAME.zip" "$OUT/$NAME.tar.gz"
zip -rq "$OUT/$NAME.zip" "$NAME"
tar -czf "$OUT/$NAME.tar.gz" "$NAME"

# Checksums
cd "$OUT"
sha256sum "$NAME.zip" "$NAME.tar.gz" > CHECKSUMS.txt

# Done
echo
echo "Packaged:"
ls -lh "$OUT/$NAME.zip" "$OUT/$NAME.tar.gz" "$OUT/CHECKSUMS.txt"

# Cleanup stage
rm -rf "$STAGE"
