#!/usr/bin/env bash
# Build the survey paper locally with the same TeX Live distribution Overleaf uses,
# via the texlive/texlive Docker image (no local TeX install needed).
#
# Usage:
#   ./build.sh          build once -> main.pdf (aux files kept in build/)
#   ./build.sh watch    rebuild automatically whenever a source file changes
#   ./build.sh clean    remove build/ and main.pdf
#   ./build.sh diff [REV]  build main_highlighted.pdf: latexdiff of the current
#                          text against git revision REV (default: the version
#                          submitted to Processes, commit 7bd0a1ec)
set -euo pipefail

IMAGE="${TEXLIVE_IMAGE:-texlive/texlive:latest}"
cd "$(dirname "$0")"

run_tex() {
    docker run --rm -i \
        -u "$(id -u):$(id -g)" \
        -e HOME=/tmp \
        -v "$PWD":/work -w /work \
        "$IMAGE" "$@"
}

LATEXMK=(latexmk -pdf -outdir=build -interaction=nonstopmode -file-line-error -halt-on-error)

case "${1:-build}" in
    build)
        mkdir -p build
        run_tex "${LATEXMK[@]}" main.tex
        cp build/main.pdf main.pdf
        echo "✅ Built main.pdf"
        ;;
    watch)
        mkdir -p build
        echo "Watching for changes (Ctrl+C to stop); PDF at build/main.pdf"
        run_tex "${LATEXMK[@]}" -pvc -view=none main.tex
        ;;
    diff)
        # Highlighted-changes version for the revision: old text struck through
        # in red, new text underlined in blue. The baseline tree is extracted from
        # git (not the working copy), so uncommitted changes are always included
        # on the "new" side only.
        REV="${2:-7bd0a1ec}"
        rm -rf build_diff && mkdir -p build_diff/old
        git -C .. archive "$REV" paper_survey | tar -x -C build_diff/old
        # latexdiff skips the preamble, where MDPI keeps \abstract and \keyword:
        # swap them for a shared placeholder, diff them separately, splice back.
        cmds=$(python3 latexdiff_preamble.py extract \
            build_diff/old/paper_survey/main.tex main.tex build_diff)
        run_tex latexdiff --flatten --type=UNDERLINE --math-markup=whole \
            --append-textcmd="abstract,keyword,acknowledgments,authorcontributions,funding,dataavailability,conflictsofinterest,institutionalreview,informedconsent,abbreviations" \
            --config="PICTUREENV=(?:picture|tikzpicture|quantikz|DIFnomarkup)[\w\d*@]*" \
            build_diff/old/paper_survey/main_ph.tex main_ph.tex > main_highlighted.tex
        rm -f main_ph.tex
        for cmd in $cmds; do
            run_tex latexdiff --type=UNDERLINE \
                "build_diff/${cmd}_old.tex" "build_diff/${cmd}_new.tex" > "build_diff/${cmd}_diff.tex"
        done
        python3 latexdiff_preamble.py splice main_highlighted.tex build_diff
        run_tex latexmk -pdf -outdir=build_diff -interaction=nonstopmode -file-line-error \
            main_highlighted.tex || true
        if [ -f build_diff/main_highlighted.pdf ]; then
            cp build_diff/main_highlighted.pdf main_highlighted.pdf
            echo "✅ Built main_highlighted.pdf (changes since $REV)"
        else
            echo "❌ main_highlighted.pdf not produced; see build_diff/main_highlighted.log" >&2
            exit 1
        fi
        ;;
    clean)
        rm -rf build main.pdf build_diff main_highlighted.tex main_highlighted.pdf
        echo "Cleaned build/ and main.pdf"
        ;;
    *)
        echo "Unknown command: $1 (expected build, watch, diff, or clean)" >&2
        exit 1
        ;;
esac
