#!/bin/bash
# vuelve a filmar solo los ratos corregidos, dos a la vez
P=C:/ComfyUI/python_embeded/python.exe; V=C:/PROYECTO/motor/v10/pelicula.py; O=C:/PROYECTO/motor/parches10; mkdir -p $O
( $P -X utf8 $V filma 278 302 $O/p1 2>&1 | tail -1; $P -X utf8 $V filma 328 341 $O/p2 2>&1 | tail -1; $P -X utf8 $V filma 665 675 $O/p4 2>&1 | tail -1 ) &
( $P -X utf8 $V filma 620 662 $O/p3 2>&1 | tail -1 ) &
wait
