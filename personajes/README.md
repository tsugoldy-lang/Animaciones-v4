# Empleado · Japón, 5,500 s

[Escena de Blender](Empleado.blend) · [Generador](empleado.py) · [Render transparente](empleado.png)

<img src="empleado.png" width="320" alt="Empleado de camisa azul en el paso de la referencia">

Se usa como plantilla el empleado de la derecha. Mantener las proporciones, la expresión, el color del vestuario y la posición de cámara de la toma proporcionada. Para cualquier corrección, comparar a la misma escala y con una superposición al 50 %.

## Registro de la toma

En una extracción de 540 × 960 del vídeo a 5,500 s se recorta una región de 336 × 482 con origen (39, 292) y se ajusta a 320 × 459. Todas las coordenadas del generador están en esa plantilla, con origen arriba a la izquierda. Un metro de escena representa 100 píxeles. La coordenada de profundidad positiva se acerca a cámara.

- Contorno del render a umbral alfa 50 % en la plantilla, 133 × 408 px desde (151, 35).
- Centros de ojos de diseño en (194, 96) y (225, 96,5). El borde del párpado toca cada ojo.
- La tarjeta está centrada en (219, 229) y los pies terminan a alturas diferentes.

La cabeza y camisa se construyen mediante perfiles de malla. El flequillo, la corbata y la identificación usan superficies frontales. Las extremidades son curvas editables. La iluminación está incorporada en los colores de vértice y materiales de emisión. Los controles permiten transformar grupos completos. Es una pose fija para la vista de cámara, sin ciclo de marcha. No se ha validado la espalda ni el perfil. Las zonas detrás del texto están interpoladas.

## Reproducir

Desde la raíz del repositorio en Blender 4.3.2, ejecutar en un proceso nuevo.

```bash
blender -b --factory-startup --python-exit-code 1 -P personajes/empleado.py -- salida/empleado
blender -b salida/empleado/Empleado.blend -o //empleado_ -f 1
```

Usar F12 para ver los materiales. Se genera un PNG RGBA de 1280 × 1836. La vista previa del repositorio está a media resolución.
