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

## Biblioteca de poses · empleado y Mateo

![Empleado](gestos-empleado.jpg)

![Mateo](gestos-mateo.jpg)

Cada cuadro es una pose independiente. Las filas de las láminas se leen de izquierda a derecha. Los dos personajes comparten proporciones y herramientas de dibujo. Mateo tiene mallas propias para la cabeza, el pelo y el chaleco.

| Cuadro | Empleado | Mateo |
|---|---|---|
| 1 | Paso | Señala |
| 2 | Saludo | Risa |
| 3 | Duda | Lee sentado |
| 4 | Asombro | Saludo |
| 5 | Enfado | Duda |
| 6 | Lee sentado | Asombro |
| 7 | Señala | |
| 8 | Risa | |
| 9 | Cansancio | |

Para generar las dos bibliotecas editables y sus PNG transparentes desde la raíz del proyecto usa Blender 4.3 en procesos independientes.

```bash
blender -b --factory-startup --python-exit-code 1 -P personajes/repertorio.py -- salida/poses empleado
blender -b --factory-startup --python-exit-code 1 -P personajes/repertorio.py -- salida/poses mateo
blender -b salida/poses/empleado.blend -a
blender -b salida/poses/mateo.blend -a
```

Para extraer una sola pose, reemplaza -a por -f y el número de cuadro. La lista poses en repertorio.py contiene las inclinaciones y los recorridos de los brazos en píxeles de plantilla. Se cambia la visibilidad de las piezas con claves en cada cuadro. Se diseñaron para la vista frontal y no se interpolan como un ciclo de movimiento.

## Encuentro en el pasillo

El empleado y Mateo caminan hacia la cámara, se reconocen, chocan las manos y se ríen. La cámara se desplaza lateralmente y se aproxima en una sola toma. El decorado y el saludo son originales. Los rasgos faciales y las credenciales se diseñaron para ángulos cercanos a la vista frontal.

Desde la raíz, con Blender 4.3.2, Python 3 con NumPy, Bash y FFmpeg con libx264 y AAC, ejecuta en una carpeta de salida nueva.

```bash
bash personajes/saludo.sh salida/saludo
```

El proceso genera las bibliotecas, Saludo.blend, 150 PNG de 540 × 960, saludo.wav y Saludo.mp4 a 30 fps. El audio sintético se añade al MP4 durante el montaje. La escena Blender conserva los controles, las curvas de las extremidades y la cámara. Las expresiones cambian por sustitución de formas. El movimiento de las extremidades se calcula en coordenadas de la escena para este recorrido específico.

| Cuadro | Acción |
|---|---|
| 1–38 | Entrada con pasos desfasados |
| 39–64 | Cambio de mirada y expresión al reconocerse |
| 65–90 | Elevación de brazos y acercamiento |
| 91–97 | Contacto de las manos |
| 98–150 | Separación, risa y cierre |

La verificación previa al render recorre los 150 cuadros y comprueba que los centros de las manos se mantengan en cuadro, que haya contacto al saludar y que los tobillos en apoyo permanezcan fijos. Si se cambian los tiempos de la acción, ajustar también la prueba y sonido.py.
