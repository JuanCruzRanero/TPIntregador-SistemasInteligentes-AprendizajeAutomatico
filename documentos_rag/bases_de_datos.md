# Bases de Datos - Modelado, Transacciones e Índices

## Normalización Relacional (1FN, 2FN, 3FN)
- 1FN: los atributos contienen valores atómicos (indivisibles) y no hay grupos repetitivos ni filas duplicadas sin identificar.
- 2FN: cumple 1FN y todo atributo no clave depende funcionalmente de la clave primaria completa (elimina dependencias parciales en claves compuestas).
- 3FN: cumple 2FN y los atributos no clave dependen únicamente de la clave primaria, sin dependencias transitivas entre atributos no clave.
- Normalizar en exceso puede requerir más JOINs en lectura; desnormalizar de forma controlada se justifica con métricas reales de lectura/escritura, no por intuición.

## ACID y Niveles de Aislamiento
- Atomicidad: la transacción se aplica completa o no se aplica nada (rollback ante fallo).
- Consistencia: lleva la base de un estado válido a otro respetando restricciones e integridad.
- Aislamiento (Isolation): controla cómo las transacciones concurrentes se afectan entre sí. Fenómenos típicos: dirty read, non-repeatable read y phantom read.
- Durabilidad: una vez confirmada (COMMIT), los cambios persisten incluso ante caídas del sistema.

## Índices y Optimización de Consultas
- Un índice (como B-Tree) acelera búsquedas y rangos a costa de espacio adicional y mayor costo en INSERT, UPDATE y DELETE.
- Hacer `SELECT *` o aplicar funciones sobre columnas indexadas en el `WHERE` suele impedir el uso eficiente del índice y provocar escaneos completos.
- Antes de optimizar una query, conviene inspeccionar el plan de ejecución (`EXPLAIN` / `EXPLAIN ANALYZE`) para detectar cuellos de botella reales.