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

Los personajes se reconocen durante la caminata, saltan al chocar las manos y celebran con dos saltos más. Se conserva el perfil original de los hombros. Los anclajes de los brazos se sitúan a 0,049 unidades hacia dentro de cada costado, a la misma altura local. Las manos en reposo quedan a 0,113 unidades del borde lateral de la prenda. El vestuario de ambos se escala desde la cintura a 90 % del ancho y 105 % del alto. Se conserva la escala de la cabeza. Estas proporciones se aplican en la escena del saludo y dejan intactas las bibliotecas de referencia.

Desde la raíz, con Blender 4.3.2, Python 3 con NumPy y pip, Bash y FFmpeg con libx264 y AAC, usa una carpeta de salida nueva.

```bash
bash personajes/saludo.sh salida/euforia
```

El proceso genera las bibliotecas, Saludo.blend, saludo.wav y Saludo.mp4 de 1080 × 1920 a 60 fps y 10 s. El montaje añade el audio sintético. El render predeterminado usa EGL en Linux con ModernGL y glcontext instalados localmente para la versión de Python de Blender. Evalúa las mallas y curvas de la escena en cada cuadro, rasteriza a 2160 × 3840 y reduce con Lanczos. Está diseñado para los materiales planos y los colores de vértice de esta escena. No interpreta nodos arbitrarios. Para renderizar con Cycles y guardar los PNG individuales, usa otra carpeta y ejecuta:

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
| 301–504 | Baile con tres saltos alternos por personaje |
| 505–540 | Segundo choque de manos en el aire |
| 541–600 | Pose final con los dos brazos en alto |

Las curvas de movimiento se evalúan cada 1/60 s. Los tiempos de dirección y sonido se expresan en la escala original de 30 fps. El cuadro de salida correspondiente a un tiempo t es 2t − 1. La función expression de saludo.py anima la apertura ocular, la mirada, los párpados, las cejas y la sonrisa. Las gafas y el pelo siguen la cabeza. La cámara permanece cerca de la vista frontal.

La verificación previa al render recorre los 600 cuadros y comprueba escala, encuadre de las manos, contacto y estabilidad de los tobillos en apoyo. También verifica siete saltos por personaje, los dos choques de manos, la variación de apertura de los cuatro ojos y la unión de las manos y los pies a sus extremidades.
