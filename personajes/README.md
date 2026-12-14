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

## Encuentro en el pasillo · tercera versión

Los personajes se reconocen durante la caminata, saltan al chocar las manos y celebran con dos saltos más. Se conserva el perfil original de los hombros. Los anclajes de los brazos se sitúan a 0,049 unidades hacia dentro de cada costado, a la misma altura local. Las manos en reposo quedan a 0,301 unidades del borde lateral de la prenda. El vestuario de ambos se escala desde la cintura a 90 % del ancho y 105 % del alto. Se conserva la escala de la cabeza. Estas proporciones se aplican en la escena del saludo y dejan intactas las bibliotecas de referencia.

Desde la raíz, con Blender 4.3.2, Python 3 con NumPy y pip, Bash y FFmpeg con libx264 y AAC, usa una carpeta de salida nueva.

```bash
bash personajes/saludo.sh salida/euforia
```

El proceso genera las bibliotecas, Saludo.blend, saludo.wav y Saludo.mp4 de 1080 × 1920 a 60 fps. El montaje añade el audio sintético. El render predeterminado usa EGL en Linux con ModernGL y glcontext instalados localmente para la versión de Python de Blender. Evalúa las mallas y curvas de la escena en cada cuadro, rasteriza a 2160 × 3840 y reduce con Lanczos. Está diseñado para los materiales planos y los colores de vértice de esta escena. No interpreta nodos arbitrarios. Para renderizar con Cycles y guardar los PNG individuales, usa otra carpeta y ejecuta:

```bash
MOTOR=cycles bash personajes/saludo.sh salida/cycles
```

| Cuadro | Acción |
|---|---|
| 1–76 | Caminata con apoyo fijo y balanceo de hombros |
| 77–128 | Reconocimiento y frenado |
| 129–179 | Preparación y despegue |
| 180–193 | Contacto en el aire |
| 194–300 | Risa, dos saltos desfasados y brazos en alto |

Las curvas de movimiento se evalúan cada 1/60 s. Los tiempos de dirección y sonido se expresan en la escala original de 30 fps. El cuadro de salida correspondiente a un tiempo t es 2t − 1. La función expression de saludo.py anima la apertura ocular, la mirada, los párpados, las cejas y la sonrisa. Las gafas y el pelo siguen la cabeza. La cámara permanece cerca de la vista frontal.

La verificación previa al render recorre los 300 cuadros y comprueba escala, encuadre de las manos, contacto y estabilidad de los tobillos en apoyo. También verifica tres saltos por personaje, la variación de apertura de los cuatro ojos y la unión de las manos y los pies a sus extremidades.

## Cámara en vuelo · toma continua

Partiendo de la escena del saludo ya generada, usa una carpeta de salida diferente para conservar la toma anterior.

```bash
bash personajes/vuelo.sh salida/euforia salida/vuelo
```

El archivo Vuelo.blend conserva la cámara frontal y activa una segunda cámara. Vuelo.mp4 incorpora cuatro barridos de aire estéreo sincronizados con los cambios de dirección. En Blender la escena queda sin mezcla de sonido. Para recuperar exactamente la actuación frontal usa Saludo.blend, porque la nueva toma compensa parcialmente la orientación de las cabezas para mantener alineadas las capas de la cara.

| Cuadros | Encuadre y recorrido |
|---|---|
| 1–36 | Salida desde los archivadores de la izquierda. Mateo entra después del empleado. |
| 37–90 | Ascenso y cruce al lado derecho del pasillo. |
| 91–145 | Descenso hasta el contrapicado y viraje a la izquierda. |
| 146–193 | Ascenso hacia el choque de manos. Se recortan los brazos exteriores en el acercamiento. |
| 194–235 | Arco a la derecha con vista alta de la celebración. |
| 236–300 | Retroceso, descenso y recuperación del horizonte. |

En vuelo.py, cada fila de flight indica cuadro, posición XYZ, objetivo XYZ, inclinación lateral en grados y focal en mm. Se interpolan con curvas cúbicas de Hermite y se guardan claves de posición, cuaternión y focal por cuadro. El sensor vertical es de 36 mm. Para ajustar el recorrido edita las filas y regenera desde la escena base.

La prueba comprueba continuidad de la trayectoria, altura, centros de ojos a partir del cuadro 37 y posición de ambas manos durante el contacto. La legibilidad y las oclusiones requieren revisión visual.

## Estudio de movimiento y toma cinematográfica

Ejecuta `bash personajes/cine.sh salida/gesto` desde la raíz en un directorio de salida nuevo. Usa las dependencias de Saludo. Se guardan dos escenas editables con sus MP4 verticales de 1080 × 1920 a 60 fps.

* **Estudio** reproduce el gesto de sentarse y recoger dos objetos en *Your Brain’s Secret Idea Zone*, desde 5,80 hasta 9,13 s. La cámara ortográfica permite comparar las proporciones proyectadas. En estudio.py las tablas pose, left y right contienen puntos de control estimados a mano sobre un lienzo de 190 × 338. Los lados corresponden al espectador. El centro de cabeza pasa de (89, 67) a (97, 97) mientras las rodillas avanzan. Las manos alcanzan los objetos cerca de 7,46 s y 8,46 s. Los puntos intermedios se interpolan. La cara es la del empleado, el fondo es simplificado y el estudio es silencioso.
* **Encuentro** aplica al saludo de ambos compañeros un tronco más estable, brazos en diagonal y una flexión del codo más localizada. El torso conserva la escala de 0,90 en X y 1,05 en Z. El movimiento de cámara de vuelo.py con --cine baja la inclinación y acerca la cámara al contacto. La iluminación y el desenfoque del fondo se componen en render_toon.py y pueden diferir de la vista de Blender.

El estudio reutiliza la escena base Saludo.blend. Para revisar únicamente los puntos de control, vuelve a ejecutar el paso de estudio.py y exporta el MP4 a un destino libre. Los archivos originales del video de referencia no se incluyen en el repositorio.
