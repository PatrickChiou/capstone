#!/bin/sh
# Build the final report:   sh build.sh          (needs pdflatex + bibtex)
# Rebuild figures first:      sh build.sh figures  (needs python3, numpy, h5py, matplotlib)
set -e
cd "$(dirname "$0")"
if [ "$1" = "figures" ]; then python3 scripts/make_final_figures.py; fi
pdflatex -interaction=nonstopmode main
bibtex main
pdflatex -interaction=nonstopmode main
pdflatex -interaction=nonstopmode main
rm -f main.aux main.blg main.log main.out
