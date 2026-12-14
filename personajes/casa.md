# Una pulgada

Desde la raíz del proyecto, con Python 3.13, EGL, FFmpeg y DejaVu Sans Bold instalado en la ruta habitual de Debian.

```sh
python3 -m pip install Pillow numpy moderngl==5.12.0 glcontext==3.0.0
python3 personajes/casa.py test
python3 personajes/casa.py ruta/al/audio.mp3
```

La prueba exporta 24 encuadres a `salida/casa/planos.jpg`. La segunda orden genera `salida/casa/Una-pulgada.mp4` y reemplaza la exportación anterior. El audio de referencia se proporciona por separado. El montaje está fijado a 900 fotogramas, con los subtítulos en español sincronizados al recorte en inglés de 30 s. El último subtítulo deja la frase abierta igual que el recorte.

La función `actor` dibuja las caras, ropa y extremidades sobre un plano RGBA que se orienta parcialmente hacia la cámara. `paint` combina estos planos con la geometría por prueba de profundidad. Las habitaciones, la calle y los muebles se construyen en coordenadas 3D. Las distancias recorridas por los objetos se exageran para que el desplazamiento sea visible en pantalla pequeña.
