#!/bin/sh
# Rigenera le indagini dei mondi: scenari, campioni, progetti, valori di riferimento, guide.
# Uso: sh scripts/worlds/aggiorna.sh [filtro sugli identificatori dei mondi]
set -e
export LC_ALL=C.UTF-8
python3 scripts/worlds/compose.py scenari
Rscript scripts/worlds/genera.R "$@"
python3 scripts/worlds/compose.py progetti
Rscript scripts/worlds/valori.R "$@"
python3 scripts/worlds/compose.py guide
