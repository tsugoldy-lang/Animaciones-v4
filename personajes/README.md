# Nico · primer personaje

![Calma, saludo y sorpresa](poses.jpg)

Abre [Nico.blend](Nico.blend) con Blender 4.3.2. Usa F12 en los cuadros 1, 31 y 61 para ver calma, saludo y sorpresa con contornos y fondo transparente. En modo sólido el contorno está en alambre para dejar visible la superficie. El sombreado usa una dirección de luz fija y emisión.

En el Outliner selecciona los objetos CTRL para girar la cabeza, el torso y las articulaciones. Usa el botón de superposiciones para ver los controles. La jerarquía usa rotaciones locales (FK). Los tres grupos EXP alternan mediante claves de escala constantes. Para cambiar la cara en otro cuadro asigna escala 1 a la expresión elegida y 0,0001 a las demás e inserta las tres claves de escala.

Las poses sirven para revisar diseño y silueta. El apoyo de los pies es manual. No incluye cinemática inversa, sincronización labial ni un ciclo de marcha.

## Regenerar desde la raíz

```bash
blender -b --factory-startup --python-exit-code 1 -P personajes/nico.py -- salida/nico
blender -b salida/nico/Nico.blend -f 1,31,61
```

El script crea una escena nueva. Usa un proceso independiente y una carpeta nueva para conservar cambios manuales. Los PNG tienen 800 × 1100 píxeles. Para usarlo en otra escena incorpora la jerarquía CTRL · Nico y sus descendientes. La cámara de retrato es independiente.
