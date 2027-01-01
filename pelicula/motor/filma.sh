#!/bin/bash
# Filma LA HISTORIA 10 en tres partes a la vez. Uso: bash filma.sh  (cada parte se puede repetir sola)
P=C:/ComfyUI/python_embeded/python.exe; V=C:/PROYECTO/motor/v10; O=C:/PROYECTO/motor/partes/v10; mkdir -p $O
[ -e /c/PROYECTO/_EN-PAUSA.txt ] && { echo "esta en pausa"; exit 1; }
for q in "a 0 262" "b 262 524" "c 524 784"; do set -- $q; ( $P -X utf8 $V/pelicula.py filma $2 $3 $O/$1 > $O/$1.log 2>&1; tail -1 $O/$1.log | cut -c1-300 ) & done; wait; echo FIN
