# Una pulgada

Desde la raíz del proyecto, con Python 3.13, EGL, FFmpeg y DejaVu Sans Bold instalado en la ruta habitual de Debian.

```sh
python3 -m pip install Pillow numpy moderngl==5.12.0 glcontext==3.0.0
python3 personajes/casa.py test
python3 personajes/casa.py ruta/al/audio.mp3
```

La prueba exporta 24 encuadres a `salida/casa/planos.jpg`. La segunda orden genera `salida/casa/Una-pulgada.mp4` y reemplaza la exportación anterior. El audio de referencia se proporciona por separado. El montaje está fijado a 900 fotogramas, con los subtítulos en español sincronizados al recorte en inglés de 30 s. El último subtítulo deja la frase abierta igual que el recorte.

La función `actor` dibuja las caras, ropa y extremidades sobre un plano RGBA que se orienta parcialmente hacia la cámara. `paint` combina estos planos con la geometría por prueba de profundidad. Las habitaciones, la calle y los muebles se construyen en coordenadas 3D. Las distancias recorridas por los objetos se exageran para que el desplazamiento sea visible en pantalla pequeña.

## Revisión con el reparto de Blender

En el entorno del proyecto, Blender 4.3 y /usr/bin/python3 comparten ABI 3.13. Instala Pillow y NumPy para ese intérprete y usa EGL. El script prepara ModernGL y glcontext en salida/revision/lib si faltan.

```sh
bash personajes/revision.sh test
/usr/bin/python3 personajes/revision.py ruta/al/audio.mp3
```

El primer comando regenera el empleado y las trece capas con el repertorio y renderizador existentes. El archivo control.jpg contiene tres muestras por bloque. Si existen /tmp/burg0.jpg a /tmp/burg59.jpg, incluye a la izquierda la referencia más cercana muestreada a 2 Hz. En su ausencia deja huecos. La segunda orden produce Pulgada-v2.mp4. Para revisar un plano nuevo incluye su inicio en cuts.

La geometría y la proyección se resuelven en casa.py. revision.py compone las piezas en pantalla y las manos usan puntos proyectados para el sofá. Los contactos se animan artísticamente, sin simulación de colisión. La cara posterior de la capucha se resuelve con el mismo perfil. La toma superior usa capas de frente sobre la cama 3D. Los acentos de luz, accesorios, vestuario y tiempos de acción son adaptaciones.
