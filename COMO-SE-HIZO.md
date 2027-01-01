# LA HISTORIA 10: cómo se hizo una película de 13 minutos con puntos de luz

Fecha: 31 de diciembre de 2026.
Escrito para que otra persona, u otra IA, lo pueda entender y repetir.

## Resumen
- **Qué es:** 13 minutos y 29 segundos. Doce meses, un minuto por mes. Abre con 2026, cierra con 2027 y el último cuadro es igual al primero.
- **De qué está hecho:** hasta 620,000 puntos por cuadro. Los mismos puntos se sueltan de una imagen y forman la siguiente.
- **De dónde salen las imágenes:** cámara de teléfono, fotos de la NASA, una toma libre del mar y figuras calculadas con matemáticas. Nada de video generado por IA.
- **Tamaño:** 1280x720, 24 cuadros por segundo, 19,416 cuadros.
- **Equipo:** una computadora portátil con tarjeta NVIDIA RTX 3060 de 6 GB, gráfica Intel integrada y 16 GB de memoria.
- **Tiempo de filmación:** cerca de media hora para toda la película, ya con el motor listo.

# 1. La idea
Un vacío, un punto, una línea, y de ahí todo. Un punto dorado acompaña cada mes: nace en el reflejo de un ojo y regresa a él. La historia va del universo a la Tierra, de la Tierra a la calle, de la calle a las manos y a una vida nueva, y termina con todos juntos.

| Mes | Constelación | Qué cuenta |
|---|---|---|
| Enero | Capricornio | ojo, 2026, un punto, una línea, los colores, la Vía Láctea |
| Febrero | Acuario | Sol, ocho planetas y trece lunas |
| Marzo | Piscis | la Tierra, el mar, la calle |
| Abril | Aries | manos en la roca, fuego, pirámide, barco, ciudad, cohete, abrazo |
| Mayo | Tauro | el barrio: flores, tenis en el cable, puesto de comida, calandria |
| Junio | Géminis | dos perritos, uno blanco, una sombra, un saludo de manos |
| Julio | Cáncer | un árbol sin hojas, una silla vacía, y un personaje que trae color |
| Agosto | Leo | el sol, el ojo, el universo |
| Septiembre | Virgo | el origen de una vida, hasta el recién nacido |
| Octubre | Libra | una mano, muchas manos |
| Noviembre | Escorpión | la Tierra en la palma y una luz por cada persona viva |
| Diciembre | Sagitario | el regreso y la rueda de los doce signos |
| Cierre | | 2027, los doce meses como un bloque cruzado por un hilo dorado, y otra vez el ojo |

# 2. Reglas que se siguieron
1. Sin letras, idioma ni voz dentro del video, para que lo entienda cualquiera.
2. Sin destellos ni parpadeos. Se mide; no se supone.
3. Todo sale de puntos. Manos, ojo y lugares son reales.
4. Despacio y en paz. La galaxia en espiral aparece una sola vez.
5. Pedir algo nuevo no significa quitar lo anterior.
6. No salen caras, placas ni letreros legibles.
7. Nada se publica sin permiso de quien aparece.

# 3. Cómo se llegó a la versión 10
Las primeras pruebas usaron video de IA convertido en puntos y se sentían falsas. Cambiar a la mano real subió la calificación; usar la caminata real la subió todavía más. **La verdad de la toma pesó más que la técnica.**

| Etapa | Qué cambió | Qué se aprendió |
|---|---|---|
| Primeras pruebas | puntos sobre video de IA | se nota falso |
| 1 a 4 | mano real y camino real | lo propio es lo que emociona |
| 5 y 6 | más escenas; se quitó una rasgadura | quitar algo querido bajó la calificación: ante la duda, sumar |
| 7 | fotos de la NASA y una luz por cada persona viva | si existe la foto real, no dibujarla |
| 8 | se cambió una mano con una bolsa | aislada sobre negro se podía leer como algo ilegal; revisar qué más podría parecer cada escena |
| 9 | 2026, 2027 y sonido real de la calle | el marco del año le da sentido |
| 10 | doce meses, motor nuevo, 13:29 | con la tarjeta de video se puede filmar todo en media hora |

# 4. Cómo funciona el motor
**Los puntos.** Cada escena entrega, para el segundo `t`, cinco listas de 620,000 datos: posición horizontal, posición vertical, color, tamaño y si el punto tapa o solo suma luz.

**Que nunca queden huecos.** Las posiciones usan la secuencia R2: `u = (0.5 + i·0.7548776662) mod 1`, `v = (0.5 + i·0.5698402910) mod 1`. Cualquier pedazo inicial de la lista cubre parejo toda la imagen.

**De una escena a otra.** Durante 3 segundos cada punto viaja de su lugar viejo al nuevo. El avance usa la curva `6u⁵ − 15u⁴ + 10u³`, que arranca y frena suave, con un pequeño remolino y un retraso distinto en cada punto. Los puntos nunca se borran: cambian de lugar y de color.

**El pintado.** Los puntos se juntan por tamaño. Los que tapan se promedian; los de luz se suman. Al final se aplica `1 − e^(−1.15·luz)`, que evita que lo brillante se queme.

**El freno de luz.** Cuando miles de puntos cruzan por el mismo lugar se forma una mancha blanca. A mitad del vuelo se mide la luz de cada zona y se baja donde se junta demasiada.

**Las tomas reales.** Se endereza el temblor, se eligen fracciones de segundo y se hacen lentas calculando el movimiento entre dos cuadros (flujo óptico). Luego cada punto toma el color de su lugar y un poco de relieve según el brillo.

**Las figuras calculadas.** El barco, el cohete, la pirámide y las etapas de la vida son superficies: se reparten puntos sobre cada pieza, se calcula hacia dónde mira y se ilumina. Una memoria de profundidad quita los que quedan atrás.

**Las constelaciones.** Los dibujos parten de grabados de 1825 de dominio público. Se acomodó su contorno en puntos y se marcaron las estrellas principales.

**La gente.** En noviembre se enciende una luz por cada persona viva según un mapa de población. La suma es 8,335,111,500.

# 5. Usar bien la computadora
- La tarjeta NVIDIA calcula y guarda. La Intel integrada abre los videos (`-hwaccel d3d11va -hwaccel_device 1`). El procesador queda casi libre.
- `-hwaccel qsv` fallaba **sin avisar** en este equipo y regresaba cero datos. Hay que comprobar que la aceleración de verdad entrega imagen.
- Cargar tomas enteras en memoria dejó libres 1.9 de 16 GB. La solución fue leer cuadro por cuadro.
- Tres filmaciones a la vez llenaron la tarjeta (5.8 de 6 GB) y una se congeló. Cada escena debe soltar su memoria al terminar. Con dos a la vez el total fue más rápido que con tres.
- Guardar con `-rc constqp -qp 15 -bf 0 -g 2000`: los cuadros clave frecuentes producían un parpadeo leve.
- Si se cierra el programa que filma, FFmpeg alcanza a cerrar bien el archivo y lo filmado se conserva.

# 6. Paso a paso
1. Ver los videos en una hoja de fotos y elegir los segundos buenos.
2. `python toma.py NOMBRE` para cada toma. Revisar su hoja.
3. `python mide_destellos.py tomas/NOMBRE.mp4`. Si pasa de 6 cambios por segundo, elegir un tramo más tranquilo.
4. `python esculturas.py SALIDA.jpg figura:segundo` para revisar las figuras.
5. `python pelicula.py foto SALIDA.jpg 131 487 620` para ver segundos sueltos sin filmar.
6. `bash filma.sh`, o `python pelicula.py filma DESDE HASTA CARPETA` por partes.
7. `python musica.py 0 1 2 …` y después `python musica.py junta`.
8. Medir cada parte. Corregir solo lo que falle con `parches.sh` y `arma.sh`.
9. `python bloque10.py saca`, `prueba` y `filma` para el cierre.
10. `python une10.py sonido` y `python une10.py video`.
11. Medir otra vez el video ya unido y verlo completo.

# 7. La música
Una sola melodía de 32 tiempos y una segunda parte de 16, a 60 pulsos por minuto para que respire. Cada mes cambia de tono e instrumentos: campanas en enero, arpa y flauta en febrero, piano como agua en marzo, tambores en abril, guitarras en mayo, pellizcos en junio, caja de música y luego banda en julio, metales en agosto, un latido en septiembre, y todos juntos en diciembre.

Todos los instrumentos son cuentas: el piano suma catorce ondas que se apagan a distinto ritmo; el arpa y la guitarra usan la cuerda pulsada de Karplus y Strong; la flauta lleva vibrato y aire. Debajo va, bajito, el sonido real de la calle en los ratos sin voces.

# 8. Que no lastime la vista
`mide_destellos.py` parte la imagen en zonas y cuenta cuántas veces por segundo sube o baja la luz 10 % o más, con la idea de la norma WCAG 2.3.1: máximo tres destellos por segundo. **Es una revisión técnica propia, no un certificado médico.**

En esta versión encontró tres tomas que pasaban del límite. Eran barridos de cámara con ramas y postes contra el cielo. Hacerlas más lentas no bastó en una de ellas; se cambió por otro tramo de la misma caminata.

# 9. Fallas y soluciones
| Falla | Causa | Solución |
|---|---|---|
| Manchas blancas entre escenas | los puntos de luz se suman al cruzarse | freno de luz por zona |
| El polo de la Tierra salía negro | las fotos de la NASA de invierno no traen el polo iluminado | se le puso hielo con la luz medida alrededor |
| Barco y cohete se veían básicos | muy pocas piezas | se rehicieron con velas, cuerdas, ventanas, propulsores y humo |
| Constelaciones encimadas | se dibujaron todas al mismo tamaño | se midieron en una rejilla y se rehicieron |
| El ojo se salía del cuadro | movimiento de la toma | se sigue la pupila cuadro por cuadro |
| La piel del bebé salía manchada | ruido de color muy fuerte | menos ruido y sombras suaves |
| Huecos en tomas de la versión anterior | tenían menos puntos | se rellenan con el color de alrededor |
| Un cambio no entró y ya se estaba filmando | el texto buscado no coincidía | comprobar el cambio antes de filmar |
| Buscar cuadros sueltos tardaba mucho | cada brinco abría el video desde el principio | sacar todos en una sola pasada |

# 10. Créditos
Están en [CREDITOS.md](CREDITOS.md).

# 11. Para usarlo en otro proyecto
1. Cambia las tomas: es lo que más se nota.
2. Escribe primero la línea de tiempo en una tabla: segundo, escena, qué se siente.
3. Empieza con un minuto, no con trece.
4. Mide destellos desde la primera prueba.
5. Enséñaselo a alguien que no sepa nada y pregunta qué entendió.
