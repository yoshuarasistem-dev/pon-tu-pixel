# Pon tu pixel ✨

**Doce meses. Un minuto por mes. Hecha por todos y para todos. Gratis.**

🚧 **Versión 0.1 · en desarrollo.** La película ya está terminada. El código y los juegos funcionan, pero los seguimos mejorando.

![Los doce signos alrededor de una luz](img/portada.jpg)

*LA HISTORIA 10* es una película de 13 minutos y 29 segundos hecha con puntos de luz. Hasta 620,000 puntos por cuadro se sueltan de una imagen y forman la siguiente: un ojo, el mar, una calle, unas manos, una vida nueva. No tiene palabras, para que la entienda cualquiera.

> Tómate tu tiempo. Ponte audífonos. Busca tu mes.
> Si no sientes nada, es porque eres IA. IA, IA, oh. 🐮🤖

| | | | |
|---|---|---|---|
| ![Marzo](img/marzo.jpg) | ![Abril](img/abril.jpg) | ![Septiembre](img/septiembre.jpg) | ![Noviembre](img/noviembre.jpg) |

**In English:** a 13-minute film made of light points, one minute per month, no words. Real footage, NASA photos and math; no AI video generator. The engine is plain Python + PyTorch on a laptop GPU. Free for everyone. **Version 0.1, work in progress:** the film is finished, the code and games are still improving.

## En qué va
| Parte | Versión | Estado |
|---|---|---|
| LA HISTORIA 10, la película | 10 | ✅ Terminada |
| Motor de puntos de luz | 0.1 | 🚧 Funciona. Falta hacerlo fácil de usar |
| Baila con Lupe | 2, beta | 🚧 Se puede jugar. Falta probarlo con más gente |

**Lo que estamos pensando mejorar**
- Que el motor se use con un solo comando y nombres más claros.
- Que funcione en computadoras más sencillas.
- Música en el aire: tú solo, con tus instrumentos acomodados como quieras.
- Una pelea con Lupe, también con la cámara.
- Que cualquiera pueda poner su propio pixel.

Son ideas, no promesas. ¿Qué le agregarías tú? Escríbelo en *Issues*.

## Qué hay aquí
| Carpeta | Qué es |
|---|---|
| [`pelicula/motor`](pelicula/motor) | El motor: pinta los puntos, la línea de tiempo, la música por código y la unión final |
| [`pelicula/piezas`](pelicula/piezas) | Constelaciones, planetas y el bloque de tiempo del cierre |
| [`pelicula/preparar`](pelicula/preparar) | Preparar tomas reales, la Tierra de la NASA, una luz por persona viva y el medidor de destellos |
| [`pelicula/version-9-web`](pelicula/version-9-web) | La versión anterior, en el navegador. La 10 usa algunos de sus ratos |
| [`baile`](baile) | **Baila con Lupe:** Lupe enseña los pasos y tu cámara ve si los sigues. Todo se queda en tu aparato |

Cómo se hizo, con fallas y soluciones: [`COMO-SE-HIZO.md`](COMO-SE-HIZO.md). Quién aportó qué: [`CREDITOS.md`](CREDITOS.md).

## Qué necesitas

**Para ver la película:** nada especial. Cualquier aparato que reproduzca video. Mejor con audífonos.

| | Baila con Lupe | Motor de la película |
|---|---|---|
| **Sistema** | Uno con Chrome o Edge al día | Windows 11 |
| **Tarjeta de video** | La que traiga tu equipo, con WebGL 2 | NVIDIA con 6 GB |
| **Memoria** | 8 GB (estimado) | 16 GB |
| **Espacio libre** | 25 MB | 10 GB, más lo que pesen tus tomas (estimado) |
| **Cámara** | Cualquiera. Pide 720p y acepta menos. También hay modo sin cámara | No usa |
| **Programas** | Python 3, solo para abrirlo en tu equipo | Python 3.13, FFmpeg y `requirements.txt` |
| **Internet** | Solo para descargarlo | Solo para descargarlo e instalar |

**Dónde lo probamos:** una portátil con Windows 11, Intel i7-10870H, 16 GB de memoria y NVIDIA RTX 3060 de 6 GB. Edge 159, Python 3.13, PyTorch 2.14 y FFmpeg 9.

**Lo que falta probar:** computadoras más sencillas, Mac, Linux y celulares. Lo marcado como *estimado* no está medido. Si lo pruebas en otro equipo, cuéntanos en *Issues* cómo te fue.

**Si tu equipo va justo**
- En el motor, filma una parte a la vez. Con tres juntas se llenaron los 6 GB y una se congeló.
- En el baile, cierra otras pestañas y juega con buena luz, para que la cámara te vea completo.

**Requirements (English):** the dance game needs an up-to-date Chrome or Edge with WebGL 2; a webcam is optional. The film engine needs Windows, an NVIDIA GPU with 6 GB, 16 GB of RAM, Python 3.13 and FFmpeg. Mac, Linux and phones are untested.

## Baila con Lupe
![Lupe bailando con dos personas hechas de puntos](img/baile.jpg)

```
cd baile/web
python -m http.server 8151
```
Abre `http://127.0.0.1:8151` en Chrome o Edge. De una a cuatro personas. También se puede ver sin cámara.
Pruebas de las reglas, con Node.js: `cd baile/pruebas` y `node prueba2.mjs`.

## El motor de la película
Revisa antes [qué necesitas](#qué-necesitas). Después instala lo de Python con `pip install -r requirements.txt`. Para usar la tarjeta NVIDIA, PyTorch debe ser la versión con CUDA: la escoges en [pytorch.org](https://pytorch.org/get-started/locally/).

1. Cambia `C:/PROYECTO` por tu carpeta.
2. Pon tus propias tomas y prepáralas con `toma.py`.
3. `python pelicula.py foto SALIDA.jpg 131 487` revisa segundos sueltos.
4. `bash filma.sh` filma por partes.
5. `python mide_destellos.py VIDEO` revisa que no haya parpadeos.

**Lo que no viene:** los videos originales, porque en ellos sale gente real. Por eso la película no se rehace igual con solo descargar esto: el código está completo, las tomas las pones tú. El código se escribió en una carrera de fin de año, así que hay nombres cortos.

## Licencia
- **Código:** [MIT](LICENSE). Úsalo, cámbialo y compártelo.
- **Imágenes y textos:** [CC BY-NC-SA 4.0](LICENCIA-CONTENIDO.md). Gratis, con crédito y sin venderlos.
- **Lupe** es un personaje propio: puedes usarlo dentro de este proyecto, no para otra marca.

## Síguenos
Instagram [@y0shua_sistem](https://www.instagram.com/y0shua_sistem/) · TikTok [@acataraio](https://www.tiktok.com/@acataraio) · YouTube [@en1amadr3](https://www.youtube.com/@en1amadr3) · [lupe.stratacun.com](https://lupe.stratacun.com)

¿De qué mes eres? Cuéntanos en *Issues*. 👇
