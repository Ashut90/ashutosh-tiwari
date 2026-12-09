#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

DEST="${1:?Provide a deployment directory}"
mkdir -p "$DEST"
DEST="$(realpath "$DEST")"

if [ -n "$(ls -A "$DEST")" ]; then
    echo "ERROR: Deployment directory must be empty."
    exit 1
fi

# Copy only tracked public website files.
while IFS= read -r -d '' file; do
    case "$file" in
        *.html|sitemap.xml|robots.txt|.nojekyll|css/*|js/*|images/*|fonts/*|locales/*|lib/*|assets/*)
            if [ -f "$file" ]; then
                mkdir -p "$DEST/$(dirname "$file")"
                cp "$file" "$DEST/$file"
            fi
            ;;
    esac
done < <(git ls-files -z)

test -f "$DEST/index.html"

echo "===== PUBLIC WEBSITE PACKAGE ====="
echo "Location: $DEST"
echo "HTML pages: $(find "$DEST" -name '*.html' | wc -l)"
du -sh "$DEST"

echo "Deployment package prepared successfully."
