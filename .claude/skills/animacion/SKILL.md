---
name: animacion
description: Crear y revisar cortos verticales de Animaciones-v4 con el reparto de Blender, actuación 2.5D y decorados 3D.
---

# Continuidad del reparto y dirección de planos

Trabaja desde la raíz. Lee personajes/README.md, analisis/ingenieria.md y analisis/ventana.md. Identifica el último personaje que aprobó el usuario. Cambiar de historia o de audio conserva el reparto base salvo petición expresa.

1. Conserva el perfil, la proporción, el solapamiento cabeza-torso sin cuello, las expresiones y los anclajes simétricos de personajes/empleado.py y personajes/repertorio.py. Comprueba también personajes/Empleado.blend y las hojas gestos-*.jpg. Separa las modificaciones de vestuario. Si falta el modelo, identifica qué falta antes de sustituirlo.
2. Selecciona frente, tres cuartos, perfil y espalda según la acción. En cenital comprueba cómo se lee el cuerpo acostado. Comprueba por separado la perspectiva de cara y cuerpo. Evita que todos los actores miren a cámara.
3. Fija primero los apoyos. Anima cadera, rodillas, tronco, cabeza y manos por separado. Incluye anticipación, esfuerzo y recuperación. Comprueba los cruces al sentarse o agacharse.
4. Construye decorados 3D con tres planos de profundidad. Añade contornos, luces locales, sombra de contacto, texturas y utilería relacionada con la acción.
5. Durante un agarre, calcula la muñeca desde el punto de contacto del objeto en cada cuadro. Verifica la separación de dedos y objeto y el deslizamiento de pies. Declara cuándo se trata de un anclaje proyectado.
6. Alinea el audio y los cambios de atención antes de animar la cámara. Registra altura, objetivo, distancia y transición. Reserva el primer plano para gestos o mediciones. Respeta la dirección de pantalla.
7. Asigna al secundario una reacción propia. Los accesorios y la iluminación deben guiar la atención sin tapar al actor.
8. Antes de exportar, compara entrada, acción principal y salida de cada plano contra la referencia a la misma escala. Revisa silueta, contactos, composición y luz. Repite las tomas con errores. Mide la duración audiovisual y comprueba el resultado codificado.

Para el ejemplo de la casa lee personajes/casa.md. No subas medios aportados por el usuario al repositorio.
