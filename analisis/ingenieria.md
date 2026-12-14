# Ingeniería inversa de dos cortos verticales

**J** · The Job Nobody Wants in Japan · 60,497 s de imagen. **C** · Why Cashiers Keep Winning The Lottery · 57,731 s de imagen. Ambos 1080 × 1920, aproximadamente 30 fps. Los nombres identifican los archivos. El análisis se limita a sus recursos audiovisuales.

**Lectura de la evidencia.** Las marcas temporales están en segundos desde el comienzo. Los CSV contienen las muestras recuperadas en orden temporal. El índice es de muestra, no de fotograma original. El intervalo permite detectar saltos. Delta RGB es la media de las diferencias absolutas por canal entre dos miniaturas RGB de 27 × 48, escala 0–255. Mide cambio de imagen global, incluyendo luz, rótulos y desplazamiento. No detecta por sí solo cortes. Se revisaron además vistas más grandes para el acabado y fragmentos de audio para el montaje. Los parámetros de software, materiales, lentes, luces y curvas son propuestas de reconstrucción. No hay proyectos fuente.

## 1. Estilo 3D y modelado

**Separación de capas.** En J 4,00 la cabeza conserva un perímetro oscuro amplio a la izquierda y fino a la derecha. El cabello presenta dos cintas claras que siguen su curva. La boca es una cuadrícula de dientes con esquinas redondeadas. El botón inferior está borroso mientras la corbata, la etiqueta y la mano tienen bordes definidos. En C 4,00 las cejas y los ojos se aclaran dentro del resplandor blanco, pero el borde exterior permanece oscuro. En C 29,03 se distinguen la montura, las cuentas amarillas y los rizos sobre una cara azulada. La estética mezcla ilustración plana, volumen suave y elementos gráficos con profundidad.

| Componente | Evidencia | Reconstrucción mínima y prueba |
|---|---|---|
| Cabeza | C 4 ocupa aproximadamente 60 % del ancho, J 4 cerca del 51 %. Frente lisa, sin nariz saliente | Elipsoide aplanado en profundidad al 65–80 %. Proyectar cara en superficie frontal con UV. Girar 25° y comprobar que la ceja lejana se acorta con la superficie |
| Pelo | Casquetes con rayas, mechón elevado en C y raya gris en J | Casquete independiente, mechón con curva biselada. Pintar brillos que permanecen con la cabeza. Modelar los rizos de silueta y pintar los interiores |
| Cuerpo | Torso sin musculatura visible, mangas y extremidades muy delgadas | Cápsula o trapecio redondeado. Brazos y piernas como curvas con 3–4 controles. Manos como bolas y zapatos como cuñas. Sin simulación de ropa en primera pasada |
| Decorado | Mesa y cajones cambian de perspectiva, carteles repiten patrones | Geometría para esquinas, marcos, tiradores y planos que se ocluyen. Atlas para ladrillos, vetas, calendario, documentos y cartelería. Dar espesor a la hoja solo si se levanta |
| Objetos clave | La llave cuelga de la mano y el borde del escritorio tapa el cuerpo | Malla para aro, mano y etiqueta. Texto vectorial sobre la cara de la etiqueta. El pivote pertenece al aro, así se puede retrasar el balanceo |

**Material recomendado.** En EEVEE, probar Diffuse BSDF → Shader to RGB → ColorRamp con dos transiciones cortas en 0,35 y 0,70 → multiplicar por albedo → Emission. Usar factores iniciales 0,62 / 0,84 / 1. Añadir una gradación suave en el rostro y conservar blancos por debajo del recorte. Para Cycles usar Principled rugosidad 0,75–0,9 con luces grandes y bandas pintadas en UV. No hay evidencia suficiente de un umbral de cel shading exacto. Un acabado de arcilla uniforme perdería la diferencia entre pelo, rostro y mobiliario.

**Tinta.** A 1080 px de ancho empezar con 12–22 px para la cabeza protagonista en primer plano, 5–10 para muebles y 2–4 para juntas. Es una jerarquía óptica variable con distancia. Usar casco invertido con normales invertidas y descarte de caras posteriores para personajes, o Line Art con colecciones separadas para siluetas y aristas seleccionadas. Excluir costuras, pestañas de muebles y curvas faciales del segundo pase. Verificar que el borde se desenfoque con el objeto al que pertenece. Renderizar tinta antes de DOF o componerla por profundidad.

## 2. Personajes y variedad

**Biblioteca modular.** Fijar el diámetro de cabeza D como unidad. Probar altura de pie 2,7–3,2 D, torso de 0,75–0,95 D, grosor de brazo 0,055–0,085 D y mano 0,12–0,16 D. Calibrar sobre una pose erguida, nunca usando las botas adelantadas de J 12 como escala. Usar color y un rasgo exterior que sobreviva al tamaño de miniatura.

| Arquetipo | Firma visual | Actuación que conviene conservar |
|---|---|---|
| J jefe | Cabello gris, traje marino, corbata roja | Ojos en arco y dientes apretados al entregar objetos. La sonrisa persiste al invadir el encuadre |
| J empleado | Pelo castaño, torso turquesa, botas oscuras | Pies sobre mesa, párpados bajos, torso reclinado. Después el espacio vacío y la postura comunican aislamiento |
| J multitud | Bloques de morado, verde, azul y naranja | Alternar perfiles, personas de espaldas y una mirada frontal. Desfasar las reacciones 2–5 cuadros |
| C protagonista | Mechón curvo, uniforme rojo, identificación blanca | Ojos circulares y boca abierta pasan a párpados horizontales. El cambio de expresión tiene más peso que un giro corporal |
| C secundarios | Sombrero de ala y bigote, o rizos y gafas con cadena | Mantener la silueta en el contraplano. Dejar libre el espacio entre mano y cara cuando gesticulan |

**Rig facial propuesto.** Un controlador de dirección de mirada, dos cejas independientes y reemplazos discretos de ojos y boca. Preparar ojos en punto, círculo abierto, arco, media tapa y cerrados. Bocas en línea, sonrisa, óvalo, dientes y caída. En J 3–4 cambia la boca mientras los arcos se mantienen. En C 3–5 cambia la apertura de ojos antes de terminar la frase. Ensayar interpolación constante para los dibujos, Bézier para la inclinación de cabeza. No se puede distinguir entre texturas, formas de malla y dibujos superpuestos desde estos renders. No hace falta construir un sistema de fonemas completo para probar la actuación narrada.

**Rig corporal.** Root → pelvis → torso → cuello → cabeza. Control de muñeca en espacio de mundo o de objeto. Enganchar al teléfono durante la pose sostenida, a la mesa al apoyar la mano. Resolver codo con polo lateral o tiradores de curva. En una reacción de 15 cuadros probar mirada en 1, cejas en 3, cabeza en 5–9, mano en 7–12 y asentamiento en 15. El desfase es una receta de prueba.

## 3. Iluminación y sombras

| Pasaje | Lectura en pantalla | Montaje propuesto |
|---|---|---|
| J 0–4,7 | Ambiente azul, acento rojo del botón, despacho ámbar | Dos estados de luz y un emisor local. Animar también una luz puntual vinculada al botón. El halo solo no ilumina el traje |
| J 5–8 y 22–28 | Techo claro, suelo azul intenso, sombras de contacto pequeñas | Área cenital ancha, relleno frontal a mitad de potencia y poca oclusión en las caras |
| J 10–14 y 33–36 | Franja amarilla diagonal cruza la pared verde, el rostro y el escritorio | Spot con máscara rectangular de bordes suavizados o proyección en coordenadas mundo. Probar la intersección en dos paredes antes de pintar la franja en UV |
| J 37–40 y 49–60 | Fachada fría con una ventana cálida, después pared azul con islotes ámbar | Ambiente azul saturado, luces prácticas cálidas y caída local. Reservar el brillo máximo para la ventana o el rostro |
| C 0–10, 18–24, 26–44 | Verde y madera pasan a magenta/azul, después cian y amarillo | Colecciones de iluminación por secuencia. En el exterior separar disco lunar, cielo en gradiente, siluetas y reflejo |
| C 44–52 | Bandas oblicuas sobre superficie cálida y ambiente azul | Proyector con persianas. No duplicar las franjas sobre el subtítulo ni sobre elementos de interfaz |

Como punto inicial usar clave a 35–50° lateral y 35° de altura, diámetro de 2–4 D, relleno entre uno y dos pasos por debajo. Probar 3200–4000 K para lámparas y 5600–7000 K para relleno, con tinte artístico adicional en azules. No se puede recuperar temperatura física de píxeles etalonados. La separación procede a menudo del contorno y del fondo, sin contraluz continua identificable. Sombras blandas de volumen y franjas gráficas de bordes más firmes coexisten. Hornear solo superficies estáticas si se necesita tiempo real. Las imágenes no permiten confirmar horneado, niebla volumétrica ni el motor.

## 4. Escenas, entorno y detalles

**Tres distancias de lectura.** En J 4 el botón grande desenfocado conduce a la mano, detrás queda el cuadro vertical. En C 4 el monitor corta la esquina inferior izquierda, el personaje ocupa el centro y los carteles pierden nitidez. En C 29 la mesa forma diagonales hacia la cara. Montar cada set con un objeto cercano, una acción legible y dos señales de lugar al fondo. Comprobar paralaje desplazando la cámara 0,3 D lateralmente.

**Economía de decorado.** J repite la puerta con ventanilla, reloj, mesa y muro verde. Suprimir accesorios modifica el sentido de la misma habitación. J 45–47 deja marcas circulares pequeñas en la superficie clara. En C la placa, los botones, las lámparas colgantes, el borde de papel, los arañazos de mostrador y las fotos repetidas evitan superficies vacías sin competir con el gesto. Crear variantes por visibilidad de colecciones y un atlas de calcomanías. El texto de utilería debe quedar en perspectiva. El subtítulo se mantiene horizontal y nítido.

**VFX.** En C 12–14 el campo negro dibuja una abertura circular que aísla la cara. En C 18–22 el cielo, el reflejo y los puntos luminosos crean profundidad. Probar una máscara animada con borde de 3–8 px, reflejo deformado por ruido suave y tarjetas emisivas dispersas. No se demuestra una simulación de partículas. En J 25–26 la pantalla blanca ocupa casi todo el área y permite cambiar de escala. En el compositor limitar Glare Fog Glow a una máscara de emisores antes de añadir texto. Para el foco, vincular un Empty al ojo o al objeto narrativo. Ajustar apertura hasta que el fondo pierda detalle y la cara conserve ambas cejas legibles.

## 5. Cámara y ritmo

**Cobertura final.** J tiene 1815 muestras de 0 a 60,464 s y C 1732 de 0 a 57,698 s. Todos los intervalos son de 33 o 34 ms. Se verificó que redondear tiempo × 30 recupera los índices consecutivos desde cero. Se midió cada posición a resolución reducida. La revisión humana se concentró en encuadres, transiciones y picos, sin inspección individual a 1080p de cada imagen.

**Unidad de montaje.** En las tablas de bloques se abre una entrada cuando cambia el centro narrativo o la vista principal. Se conserva la misma entrada durante una maniobra de ida y vuelta si vuelve al objeto inicial. Los límites son aproximados, habitualmente al centro de una mezcla. De este modo se puede medir un plano editorial aunque la cámara virtual no se detenga.

| Vídeo | Bloques | Media | Mediana | Equivalente medio |
|---|---:|---:|---:|---:|
| J | 27 | 2,24 s | 2,15 s | 67 cuadros |
| C | 22 | 2,62 s | 1,97 s | 79 cuadros |

La media de C aumenta por la espera de 11,1 s entre 32,6 y 43,7. Sin ese bloque los otros 21 promedian 2,22 s. No se dispone de una lista de cortes físicos del editor. En un guion técnico empezaría con una unidad de dos segundos y permitiría prolongaciones donde el fondo cambie el significado.

**Movimiento.** J 0–2,35 combina aproximación, recorrido vertical hasta el techo y vuelta al objeto rojo. Hay cambio de tamaño y perspectiva, compatible con traslación y tilt. J 5–7 usa la apertura lateral de escritorios durante el retroceso. J 20–21,55 introduce roll y picado. J 36,45–39,7 reduce una ventana hasta convertirla en un punto de la fachada. C 1,25–1,7 baja al detalle y C 16–16,5 vuelve rápidamente al rostro. C 18–21 admite un arco corto alrededor del vehículo o rotación del propio prop. La imagen no resuelve cuál de los dos se animó. Los horizontes controlados y las pausas no justifican ruido handheld permanente.

**Calibración reproducible.** Fijar Sensor Fit Vertical, altura 36 mm y 9:16 antes de comparar focales. Ensayar 22–28 mm para recorrido por muebles, 32–45 para diálogo y 50–65 para detalle con menos fuga. Son valores de trabajo. Calcular distancia ≈ focal × altura real del objeto / (36 × fracción vertical ocupada). Para cabeza de 0,46 m al 34 % de altura y 40 mm, colocar cámara a 1,50 m. Si la cabeza encaja pero el fondo parece demasiado grande, reducir focal y acercarse en proporción. Medir el borde de la mesa para comprobar la fuga.

**Curvas de cámara.** Separar raíz de trayectoria, pivote de inclinación, roll y objetivo. Mantener el objetivo anclado antes de cambiar foco. Para transición de 12 cuadros ensayar progreso de 0, 8, 50, 92 y 100 % en cuadros 0, 3, 6, 9 y 12. Para la conversación mover solo 5–12 % de distancia durante 45–75 cuadros. Hacer una pasada sin motion blur y otra con obturador 0,2–0,35. Conservar la que deje leer el objeto en pausa. En la espera animar las poses y la puerta por separado de la cámara.

## 6. Transiciones y edición

**Pruebas de montaje cuadro a cuadro.** Índice desde cero. Los rangos delimitan ventanas de inspección. Los máximos indican velocidad de cambio visual dentro de cada ventana, no el instante de un corte.

| Clip y cuadros | Máximo local (cuadro / delta) | Evolución visible y decisión de montaje |
|---|---|---|
| J 30–44 | 36 / 46,6 | El personaje sube en pantalla y cambia de escala hasta quedar bajo el techo. Mantener continuidad de eje |
| J 64–78 | 68 / 51,1 | El botón vuelve a dominar y aparece mobiliario cálido a través de la vista previa. Empalmar por el círculo rojo en capas |
| J 132–146 | 139 / 18,9 | Jefe y oficina blanca coexisten brevemente. Fundido cruzado durante movimiento |
| J 406–420 | 413 / 10,5 | El empleado y la visita se transparentan sobre la puerta. Probar mezcla de 6–9 cuadros |
| J 1088–1102 | 1094 / 16,4 | Escritorio y ventana cálida se solapan, después continúa el alejamiento. Mantener color de enlace |
| J 1422–1436 | 1430 / 18,6 | Las marcas sobre la mesa ceden al grupo del pasillo. El suelo azul amortigua el cambio |
| C 38–52 | 44 / 42,2 | El torso sale por arriba mientras crece la superficie de mesa. Barrido vertical dentro del espacio |
| C 174–188 | 180 / 9,3 | Doble silueta al pasar al contracampo. Fundir ambos fondos con el eje de mirada alineado |
| C 368–382 | 371 / 15,5 | La papelera se mezcla con el círculo oscuro. Usar la forma como enlace y expandir máscara |
| C 480–494 | 487 / 37,0 | Del tablero al cuerpo y a la cara. La franja roja conecta las escalas |
| C 970–984 | 979 / 7,2 | El cian y el amarillo coexisten durante varios cuadros. Puente cromático hacia la espera |
| C 1305–1319 | 1309 / 26,0 | La escena del grupo se contrae dentro de un marco. Proyectar el último render sobre una tarjeta y retroceder |

El pico más grande de esta selección es un movimiento con coincidencia de forma. El cambio a la sala amarilla apenas supera 7. Un detector de cortes por umbral único confundiría ambos. Para separar mecanismos buscar continuidad de líneas, presencia simultánea de dos siluetas y trayectoria del primer término. Un marco que tapa parte de la vista permite ocultar una unión, aunque no demuestra un corte oculto. No hay motivo para imponer cortes secos sistemáticos ni un whip pan en cada frase.

**Sincronía escuchada.** J 0–6 abre con la afirmación del narrador sobre el puesto, pasa por el botón y reserva «way worse» para la sonrisa y la llave. En J 49–59 el juego verbal alrededor de «fire» coincide con el pulsador de incendio. La lista de pérdidas se acompaña con el recorrido por la pared y «wait» deja espacio al regreso a la puerta. C 0–6 distribuye la frase entre mostrador, detalle y reacción, con cambio de entonación en la cita directa. C 32–42 usa «five», «ten» y la apertura de puerta como señales de actuación. La música permanece debajo de la voz en los fragmentos escuchados. No se midió un BPM ni una sincronización de todos los cortes a compás.

**Tipografía.** Grupos breves de una a tres palabras con sans pesada blanca, borde negro y sombra corta, centrados cerca del 70–72 % de altura en J 4 y C 4. A 1080 × 1920 probar tamaño 68–78 px, borde 6–8 px y sombra de 3–5 px. Medir la caja visible porque el tamaño nominal depende de la fuente. Renderizar después de desenfoque y etalonaje. Si el objeto está debajo del texto, mover el objeto durante el bloqueo antes de alterar el anclaje de lectura.

**Estructura de retención.** J plantea la contradicción, enseña una ventaja aparente, repite el lugar mientras desaparecen estímulos y cierra sobre la misma puerta. C encadena acción, reacción, fantasía, regreso al entorno físico, espera y reinterpretación de una imagen anterior. La espera funciona porque el público ya aprendió dónde mirar y puede detectar la figura del fondo antes de que alcance al personaje. Para una pieza original asignar a cada bloque una pregunta visual y una modificación verificable del encuadre. Eliminar el movimiento si no ayuda a encontrar esa modificación.

## Pipeline propuesto para Claude Code

1. **Guion y voz.** Grabar voz guía propia a 48 kHz. Con faster-whisper obtener palabras con tiempos y corregirlas escuchando, especialmente nombres y pausas. Claude Code prepara un JSON con inicio inclusivo, fin exclusivo, palabra objetivo, intención, set, pose, cámara, transición y punto de atención. Redondear tiempos absolutos a cuadros para evitar deriva acumulada.
2. **Preproducción.** Python y Pydantic validan continuidad, duración, existencia de objetos y ausencia de cruces de cámara imprevistos. Crear un guion gráfico con tres vistas por plano, entrada, máxima acción y salida. Para probar el lenguaje usar una historia original, por ejemplo un ascensor que siempre vuelve al mismo piso.
3. **Biblioteca.** Blender 4.3 con colecciones enlazadas para cuerpo, caras, accesorios y sets. SVG con Inkscape para letreros y bocas. Pillow para atlas. Usar modelos GLB de licencia comprobada para mobiliario secundario, normalizar escala, simplificar aristas y reasignar paleta. Generación de imagen opcional para conceptos o patrones planos. Generación de vídeo solo para pruebas si no se necesita continuidad exacta.
4. **Ejecución.** Claude Code escribe y versiona scripts bpy. Ejecutar Blender en segundo plano para generar escenas y cotas de cámara. Usar un servidor MCP local de Blender opcional para inspeccionar transformaciones y ajustar encuadres en sesión interactiva. Registrar los cambios aprobados en el JSON o script. El render por lotes debe funcionar sin depender de la sesión MCP.
5. **Animación y composición.** Usar acciones de pose reutilizables y curvas independientes para cámara y mirada. Renderizar primero a 270 × 480. Al aprobar ritmo, usar EEVEE a 1080 × 1920 con pases de profundidad y máscaras. Reservar cuadros extra en ambos extremos de las mezclas. Para una transición centrada en el cuadro 90 y duración 8, comenzar en 86 y terminar antes de 94. Extender el plano saliente cuatro cuadros y adelantar el entrante otros cuatro. Así la duración total se conserva.
6. **Montaje.** En Blender Compositor resolver proyecciones, máscaras y desenfoque. En FFmpeg usar xfade para fundidos simples con entradas del mismo tamaño, frecuencia, formato y base temporal. Generar ASS con pysubs2, incrustar con libass, mezclar sonido y exportar H.264 y AAC. Para previsualización web opcional usar Three.js y GLTFLoader con las mismas cámaras. Verificar aparte contornos y shaders, que no se transfieren íntegros a glTF.
7. **Control de calidad.** Ver en silencio a tamaño móvil, comprobar la lectura del objeto antes de cada reacción, mirar los bordes a velocidad reducida y comparar las versiones con y sin mezcla. Revisar sincronía a ±2 cuadros de la palabra elegida, separación de manos, persistencia de gafas y contraste del subtítulo. Confirmar con ffprobe duración, resolución y conteo. Guardar versiones de Blender, fuentes, hashes de assets y semilla.

Ejemplo de dato de planificación para una escena original. El campo de transición se interpreta centrado en la salida del bloque.

```json
{"id":"P03","in":54,"out":114,"cue":92,"palabra":"otra","set":"ascensor","pose":"mirada_arriba","prop":"indicador","camara":{"sensor_vertical_mm":36,"focal_mm":38,"objetivo":"piso","avance_m":0.22},"salida":{"tipo":"fundido","cuadros":8}}
```

Orden de prueba recomendado. Primero una escena de seis segundos con dos personajes y un objeto. Aprobar por separado la lectura de silueta, la transición entre escalas y la coincidencia con voz. Conservar una imagen de referencia interna de cada material antes de multiplicar escenas.
