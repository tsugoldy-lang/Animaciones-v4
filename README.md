# Animaciones v4

[Especificación de producción](analisis/ingenieria.md) · [Visor interactivo](analisis/visor.html)

Descarga el HTML y ábrelo localmente para recorrer el color medio, el cambio visual y las anotaciones. El visor incluye sus datos y funciona sin conexión.

| Referencia | Mediciones RGB | Bloques editoriales |
|---|---|---|
| Japón | [1815 muestras](analisis/japon.csv) | [27 bloques](analisis/japon-bloques.csv) |
| Caja | [1732 muestras](analisis/caja.csv) | [22 bloques](analisis/caja-bloques.csv) |

Los parámetros de reconstrucción son estimaciones. Los bloques representan cambios de atención y pueden incluir movimientos continuos. Las muestras se midieron a 27 × 48. Los originales audiovisuales quedan fuera del repositorio.

## Prototipo experimental

El ejemplo del ascensor prueba dos cámaras, poses y subtítulos a 270 × 480 en Cycles. Sirve para comprobar el flujo de trabajo. El acabado propuesto en EEVEE sigue pendiente.

Desde la raíz, con Blender 4.3, Bash y FFmpeg con libass, usa una carpeta de salida nueva.

```bash
blender -b --factory-startup -P prototipo/scripts/crear.py -- prototipo/ejemplo.json salida
blender -b salida/escena.blend -a
bash prototipo/scripts/montar.sh salida
```

Para incluir voz, coloca voz.wav dentro de salida antes del montaje. El script independiente medir.py requiere Python, NumPy, FFmpeg y ffprobe. Ejecuta `python3 prototipo/scripts/medir.py original.mkv mediciones.csv` para medir a 108 × 192 con tiempos del archivo. Esa escala produce valores distintos de los CSV de referencia.

## Correcciones

Mientras el PR siga abierto, añadir commits a su rama. Indicar referencia, tiempo o cuadro, evidencia y ajuste. Si cambian los datos, actualizar también la copia integrada del visor y revisar los recuentos. Tras la integración, partir de main actualizada para el siguiente PR.
