#!/usr/bin/env bash
# Export local Markdown files with Pandoc and headless LibreOffice Writer.
set -euo pipefail

if [[ $# != 1 ]]; then
    echo "Usage: bash export_documents.sh DIRECTORY | --check-dependencies" >&2
    exit 2
fi
backend=${READABLE_VERILOG_DOC_BACKEND:-LibreOffice}
case "${backend,,}" in
    auto|libreoffice) ;;
    *) echo "> ERR: [Export] Linux supports LibreOffice Writer; requested: $backend" >&2; exit 2 ;;
esac
missing=()
for tool in pandoc python3; do
    command -v "$tool" >/dev/null || missing+=("$tool")
done
office=$(command -v soffice || command -v libreoffice || true)
[[ -n "$office" ]] || missing+=("LibreOffice Writer (soffice/libreoffice)")
if (( ${#missing[@]} )); then
    printf '> ERR: [Export] Missing from PATH: %s\n' "${missing[@]}" >&2
    exit 1
fi
if [[ $1 == --check-dependencies ]]; then
    echo "> INFO: [Export] Markdown=Pandoc / LibreOffice=$office"
    exit 0
fi
layout=$(cd -- "$(dirname -- "$0")" && pwd)/writer_layout.py
cd -- "$1"
root=$PWD
stage=$(mktemp -d "$PWD/.render-XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
profile=$(python3 -c 'import pathlib,sys; print(pathlib.Path(sys.argv[1]).as_uri())' "$stage/profile")
find . -path './media' -prune -o -name '.render-*' -prune -o -type f -name '*.md' -print0 > "$stage/files"
while IFS= read -r -d '' md; do
    (
        cd -- "$(dirname -- "$md")"
        file=${md##*/}
        style=()
        input=gfm-raw_html
        case "$file" in
            spec.md|*_spec.md|*-spec.md)
                style=(--spec)
                ;;
            manual.md) style=(--manual) ;;
            *.*.md) style=(--source) ;;
            *) if [[ -f "$root/manual.md" && "$PWD" != "$root" ]] || grep -q '<!-- source-sha256:' "./$file"; then
                   style=(--source)
               fi ;;
        esac
        if (( ${#style[@]} )); then input=gfm-raw_html+tex_math_dollars; fi
        # Resolve relative image paths against the document that owns them.
        pandoc --from="$input" --to=json --output="$stage/source.json" "./$file"
        python3 "$layout" --check-media "$stage/source.json" "$root"
        pandoc --from=json --to=docx --resource-path=. --fail-if-warnings --output="$stage/source.docx" "$stage/source.json"
        python3 "$layout" "$stage/source.docx" "$stage/print.docx" "${style[@]}"
        for filter in 'doc:MS Word 97' 'pdf:writer_pdf_Export'; do
            "$office" "-env:UserInstallation=$profile" --headless --convert-to "$filter" --outdir "$stage" "$stage/print.docx"
            if [[ ! -s "$stage/print.${filter%%:*}" ]]; then
                echo "> ERR: [Export] Writer produced no ${filter%%:*} for $md" >&2
                exit 1
            fi
        done
        mv -f -- "$stage/print.doc" "${file%.md}.doc"
        mv -f -- "$stage/print.pdf" "${file%.md}.pdf"
        echo "> INFO: [Export] $md -> DOC, PDF"
    ) </dev/null
done < "$stage/files"
