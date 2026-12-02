# TP Integrador - Sistemas Inteligentes - Aprendizaje Automático: Simulador de Entrevistas Técnicas.
Trabajo Final de la materia Sistemas Inteligentes, mejorado con los conocimientos adquiridos en la asignatura Aprendizaje Automático, ambas dictadas en Universidad Nacional de Luján dentro de las carreras Licenciatura en Sistemas de Información y Analista Universitario en Ciencias de Datos, respectivamente.

Alumno: Ranero, Juan Cruz.
Legajo Sistemas: 187844.
Legajo Datos: 199745.

# Explicación del trabajo

Consiste en un simulador de entrevistas técnicas conversacionales con agente en LangGraph, recuperación de contexto mediante RAG (FAISS), generación con Groq (`openai/gpt-oss-20b`), síntesis de voz con Edge-TTS y un frontend web interactivo.

## Problema y datos

* **Qué problema busca resolver:** practicar entrevistas técnicas solo o preparar preguntas de distintos niveles de complejidad suele ser bastante incómodo o raro si no tenés con quién probar. La idea es tener un entrevistador que evalúe, repregunte y cierre con un feedback concreto.
* **A quién le sirve:** a estudiantes o gente que está preparando entrevistas en áreas como Redes, Base de Datos y Programación y quiere ver cuáles son sus puntos fuertes y sus falencias.
* **De dónde salen los datos:**
  * **Material técnico para RAG:** archivos `.md` dentro de `documentos_rag/` (`redes.md`, `bases_de_datos.md`, `programacion.md`) que se indexan con FAISS en `rag.py` para dar contexto técnico al responder y preguntar.
  * **Historial de entrevistas:** un archivo de texto (`memoria_entrevistas.txt`) donde van quedando las devoluciones y notas de sesiones anteriores.
  * **Acceso:** todo lo necesario está en este repositorio, no hace falta bajar datasets externos ni nada por el estilo. Solo tenés que tener tu propia API key de Groq en un `.env` local (que queda afuera de Git por el `.gitignore`).

## Enfoque e implementación

* **Agente y estado:** armé el entrevistador como un grafo con estado (`EstadoEntrevista`) que lleva los mensajes, el área, el nivel de dificultad y si ya toca cerrar la entrevista.
* **Memoria episódica y memoria de trabajo:**
  * **Entre entrevistas:** separé los registros por bloques y los filtré por área para no mezclar, por ejemplo, una entrevista de Base de Datos cuando estoy evaluando Redes, ni cortar a ojo por cantidad de caracteres. También le di más peso a retomar temas flojos de sesiones anteriores de la misma área.
  * **Dentro de la entrevista:** cuando hay varios mensajes, dejo los últimos turnos completos y armo un resumen corto de lo anterior para no inflar el contexto ni andar repitiendo lo mismo innecesariamente.
* **RAG, LLM y API:** `rag.py` busca fragmentos relacionados con la consulta y el área, `agente.py` usa `openai/gpt-oss-20b` por Groq con `temperature=0.5`, y `main.py` expone `/entrevista`.

## Ejecución y resultados

Dejo el tema de cómo ejecutar el proyecto para el final. Allí se puede ver el paso a paso bien claro (ya lo tenía detallado de Sistemas Inteligentes, sigue siendo el mismo proceso).

* **Qué se probó y qué salió:** probé el flujo completo de turnos, el corte automático al llegar al límite con guardado en `memoria_entrevistas.txt` y el filtro por área al leer la memoria previa.

## Uso en la situación real

* **Cómo se usaría:** el usuario elige área y nivel, va respondiendo preguntas y el sistema le devuelve una corrección/evaluación, la siguiente pregunta (o el cierre con nota al final) y el audio. Serviría como herramienta de práctica o autoevaluación previa a una entrevista real.
* **Limitaciones y cuidados:** el modelo puede "errar" o sonar repetitivo si el contexto del RAG es corto o la respuesta del usuario es muy ambigua, y obviamente no reemplaza a un entrevistador humano. Además, guardar todo en `memoria_entrevistas.txt` sirve bien para uso local/académico, pero no está pensado para un sistema multiusuario en producción.

# ¿Cómo correr el proyecto?

1. Requisitos previos
- Git.
- Python 3.10 o superior.
- Node.js (versión LTS).

2. Clonar el Repositorio de GitHub

git clone link_del_repo

cd carpetaDelProyecto

3. Configurar el Backend (Python)
- En una terminal nueva (Terminal 1, de ahora en más), crear y activar el entorno virtual, y luego instalar las dependencias. Todo esto debe hacerse con los siguientes comandos:

python -m venv entorno_tp

.\entorno_tp\Scripts\activate

(con entorno_tp ya activo, instalar lo siguiente)

pip install fastapi uvicorn groq edge-tts python-dotenv pydantic langchain-core langchain-groq langgraph

4. Configurar el Frontend (React + Vite)
- En una nueva terminal (Terminal 2, de acá en más), instalar las dependencias visuales de la interfaz de React con los siguientes comandos:

cd frontend-simulador

npm install

npm install axios

5. Levantar los Servicios en Simultáneo
- Para iniciar el simulador, se necesitan las dos terminales corriendo al mismo tiempo.

Terminal 1 (Backend) -> (entorno_tp)> uvicorn main:app --reload

El sistema avisará que está escuchando en localhost.

Terminal 2 (Frontend) -> npm run dev

Vite iniciará la web. Presionar Ctrl + Clic sobre el enlace local que aparece en consola (normalmente http://localhost:5173).

6. Apagar los servicios para su finalización

Para liberar los puertos correctamente al finalizar:

- Terminal 2 (Frontend): Ctrl + C. Si pregunta "¿Desea terminar el trabajo en lote?", presionar S y Enter.
- Terminal 1 (Backend): Ctrl + C para detener el servicio y tomar el control de la consola. Para apagar el entorno virtual, ejecutar: (entorno_tp)> deactivate
