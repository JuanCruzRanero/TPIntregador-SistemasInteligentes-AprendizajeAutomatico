# Programación y Arquitectura de Software

## Estructuras de Datos y Complejidad
- La notación Big-O describe el crecimiento asintótico del tiempo o memoria frente al tamaño de entrada $n$ (peor caso o caso promedio según el análisis).
- Acceso por índice en arreglo contiguo: $O(1)$; búsqueda lineal: $O(n)$; búsqueda binaria en estructura ordenada: $O(\log n)$.
- Tablas hash ofrecen búsqueda, inserción y borrado promedio en $O(1)$, degradándose si hay colisiones excesivas o mal hash.
- Elegir estructura implica trade-offs: por ejemplo, una cola FIFO o priority queue/heap se elige según el orden de procesamiento requerido.

## Buenas Prácticas, Modularidad y Errores
- Separar responsabilidades en módulos o funciones pequeñas mejora la legibilidad, el testeo y el mantenimiento.
- Validar entradas en los bordes del sistema (APIs, archivos externos, respuestas de terceros) evita fallos silenciosos o excepciones no controladas.
- Manejar timeouts, reintentos con criterio y degradación elegante es clave cuando se depende de servicios externos o recursos limitados.

## Debugging y Criterio Técnico
- Frente a un bug, conviene reproducirlo, aislar el componente que falla, revisar logs/trazas y formular hipótesis verificables en vez de cambiar código al azar.
- Justificar decisiones técnicas implica explicar ventajas, desventajas y límites del enfoque elegido frente a alternativas.