import os
from typing import Annotated, TypedDict
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from rag import buscar_contexto_rag

load_dotenv()

SEPARADOR_BLOQUE = "========================================="
MAX_SESIONES_POR_AREA = 2
MAX_CHARS_MEMORIA = 1800
ULTIMOS_MENSAJES_VENTANA = 6


class EstadoEntrevista(TypedDict):
    mensajes: Annotated[list, add_messages]
    nivel_dificultad: str
    area: str
    es_ultimo_turno: bool


llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.5)


def _cargar_memoria_area(
    ruta_archivo: str, area_actual: str, max_sesiones: int = MAX_SESIONES_POR_AREA
) -> str:
    if not os.path.exists(ruta_archivo):
        return "No hay registros de entrevistas previas. Esta es la primera sesión del candidato."

    with open(ruta_archivo, "r", encoding="utf-8") as f:
        contenido = f.read()

    bloques_crudos = [b.strip() for b in contenido.split(SEPARADOR_BLOQUE) if b.strip()]
    area_norm = area_actual.strip().lower()

    bloques_area = []
    for bloque in bloques_crudos:
        primera_linea = bloque.splitlines()[0].lower() if bloque.splitlines() else ""
        if (
            f"área evaluada: {area_norm}" in primera_linea
            or f"area evaluada: {area_norm}" in primera_linea
        ):
            bloques_area.append(bloque)

    if not bloques_area:
        return f"No hay entrevistas previas registradas para el área '{area_actual}'."

    ultimos_bloques = bloques_area[-max_sesiones:]
    texto_formateado = "\n\n".join(
        f"{SEPARADOR_BLOQUE}\n{b}\n{SEPARADOR_BLOQUE}" for b in ultimos_bloques
    )

    if len(texto_formateado) > MAX_CHARS_MEMORIA:
        texto_formateado = texto_formateado[-MAX_CHARS_MEMORIA:]

    return texto_formateado


def _extraer_foco_previo_area(memoria_filtrada: str, area_actual: str) -> str:
    if not memoria_filtrada or "No hay entrevistas previas" in memoria_filtrada:
        return (
            f"Sin antecedentes previos en {area_actual}: enfocá la evaluación en los "
            f"fundamentos y el nivel solicitado."
        )

    bloques = [
        b.strip()
        for b in memoria_filtrada.split(SEPARADOR_BLOQUE)
        if b.strip()
    ]
    resumenes = []
    for i, bloque in enumerate(bloques, start=1):
        lineas = [ln.strip() for ln in bloque.splitlines() if ln.strip()]
        encabezado = lineas[0] if lineas else f"Sesión {i}"
        cuerpo = " ".join(lineas[1:])
        cuerpo_corto = (cuerpo[:260] + "...") if len(cuerpo) > 260 else cuerpo
        resumenes.append(f"- Registro {i} ({encabezado}): {cuerpo_corto}")

    return (
        "ANTECEDENTES CLAVE A PRIORIZAR EN ESTA ÁREA:\n"
        + "\n".join(resumenes)
        + "\nAcción esperada: retomá activamente algún concepto o debilidad de estas sesiones "
        "previas para verificar evolución, recordándole brevemente el antecedente sin dar la respuesta."
    )


def _construir_memoria_trabajo(mensajes: list) -> tuple[str, list]:
    """
    Separa los turnos más antiguos en un resumen breve de memoria de trabajo
    y conserva solo los últimos ULTIMOS_MENSAJES_VENTANA mensajes completos.
    """
    if len(mensajes) <= ULTIMOS_MENSAJES_VENTANA:
        return "", mensajes

    mensajes_antiguos = mensajes[:-ULTIMOS_MENSAJES_VENTANA]
    mensajes_recientes = mensajes[-ULTIMOS_MENSAJES_VENTANA:]

    extractos = []
    for idx, msg in enumerate(mensajes_antiguos, start=1):
        rol = "Candidato" if getattr(msg, "type", None) == "human" else "Entrevistador"
        texto_limpio = " ".join(str(msg.content).split())
        if len(texto_limpio) > 140:
            texto_limpio = texto_limpio[:137] + "..."
        extractos.append(f"- Turno {idx} ({rol}): {texto_limpio}")

    resumen = (
        "RESUMEN DE MEMORIA DE TRABAJO (TURNOS ANTERIORES DE ESTA SESIÓN):\n"
        + "\n".join(extractos)
    )
    return resumen, mensajes_recientes


def _guardar_cierre_entrevista(
    ruta_archivo: str, area: str, nivel: str, devolucion: str
) -> None:
    bloque = (
        f"\n{SEPARADOR_BLOQUE}\n"
        f"ÁREA EVALUADA: {area} | NIVEL: {nivel}\n"
        f"DEVOLUCIÓN DEL EXAMINADOR:\n{devolucion.strip()}\n"
        f"{SEPARADOR_BLOQUE}\n"
    )
    with open(ruta_archivo, "a", encoding="utf-8") as f:
        f.write(bloque)


def nodo_entrevistador(state: EstadoEntrevista):
    area_elegida = state.get("area", "Redes Informáticas")
    nivel = state.get("nivel_dificultad", "Trainee")
    archivo_memoria = "memoria_entrevistas.txt"

    historial_largo_plazo = _cargar_memoria_area(archivo_memoria, area_elegida)
    todos_los_mensajes = state.get("mensajes", [])
    resumen_sesion, mensajes_ventana = _construir_memoria_trabajo(todos_los_mensajes)

    # Tomo el último mensaje del usuario (si existe) para consultar el RAG
    ultimo_mensaje_usuario = ""
    for msg in reversed(todos_los_mensajes):
        if getattr(msg, "type", None) == "human":
            ultimo_mensaje_usuario = str(msg.content)
            break

    contexto_rag = buscar_contexto_rag(
        consulta=ultimo_mensaje_usuario or f"Fundamentos y evaluación de {area_elegida}",
        area=area_elegida,
        k=2,
        max_chars=1200,
    )
    bloque_rag = (
        f"\nMATERIAL DE REFERENCIA TÉCNICA (RAG):\n{contexto_rag}\n"
        if contexto_rag
        else ""
    )
    bloque_memoria_trabajo = f"\n{resumen_sesion}\n" if resumen_sesion else ""

    if state.get("es_ultimo_turno", False):
        instrucciones = f"""Sos un entrevistador técnico. LA ENTREVISTA HA FINALIZADO POR TIEMPO.
        Tu única y última tarea es dar un feedback final sobre el desempeño del candidato en el área de {area_elegida}.
        {bloque_memoria_trabajo}
        {bloque_rag}
        REGLAS ESTRICTAS DE DESPEDIDA:
1. Evalúa detalladamente lo que respondió bien y los conceptos que debe repasar.
2. Dale una nota final del 1 al 10. Esa nota debe ser estrictamente objetiva y basada en su desempeño técnico, no en su personalidad ni en su actitud. Si alguien no supo responder ninguna pregunta, debe recibir una nota de 1. Si alguien respondió bien algunas preguntas, puede recibir una nota más alta. El 10 es para alguien que respondió correctamente a todas las preguntas y demostró un conocimiento profundo del área.
3. Despídete formalmente cerrando el proceso de selección.
4. PROHIBICIÓN ABSOLUTA: Tienes terminantemente prohibido usar signos de interrogación (?) en tu respuesta. NUNCA le preguntes al candidato qué opina de la nota, ni le ofrezcas continuar. Esto es un monólogo final de cierre.
        """
    else:
        if nivel == "Senior":
            regla_dificultad = "EXIGENCIA SENIOR: Planteá escenarios complejos de arquitectura, problemas en producción, optimización profunda y cuellos de botella. PROHIBIDO hacer preguntas teóricas básicas de manual."
        elif nivel == "Semi-Senior":
            regla_dificultad = "EXIGENCIA SEMI-SENIOR: Evaluá resolución de problemas integrales, configuración avanzada y toma de decisiones técnicas. Exigí profundidad analítica."
        elif nivel == "Junior":
            regla_dificultad = "EXIGENCIA JUNIOR: Evaluá conocimientos prácticos, herramientas de uso diario y comprensión general de cómo funcionan los sistemas por debajo."
        else:
            regla_dificultad = "EXIGENCIA TRAINEE: Evaluá conceptos teóricos fundamentales, definiciones básicas y estructuras elementales de esta tecnología."

        foco_pasado = _extraer_foco_previo_area(historial_largo_plazo, area_elegida)

        instrucciones = f"""Sos un entrevistador técnico experimentado y extremadamente estricto. 
        Hoy te toca evaluar a un candidato EXCLUSIVAMENTE para el área de: {area_elegida}.

        ÉNFASIS EN ENTREVISTAS PASADAS:
        {foco_pasado}
        
        HISTORIAL DE EXÁMENES PASADOS DEL CANDIDATO EN ESTA ÁREA:
        {historial_largo_plazo}
        {bloque_memoria_trabajo}
        {bloque_rag}
        REGLA DE EVOLUCIÓN (AVANCES ENTRE SESIONES):
        Analizá el historial de exámenes pasados de esta misma área. Si ves que el candidato cometió errores en un tema anteriormente, volvé a preguntarle sobre ese concepto (recordándole que falló en eso en entrevistas pasadas) en esta sesión para evaluar si estudió y progresó. Nunca repitas exactamente las mismas preguntas de las sesiones anteriores. NUNCA menciones la nota que le diste en entrevistas pasadas. Solo preguntale sobre los conceptos que falló en el pasado y evaluá si mejoró. No des respuestas sobre respuestas pasadas, a lo sumo mencioná el concepto para recordarle que falló en eso antes.

        ENFOQUE TEMÁTICO:
- Si el área es "Redes", enfócate en el modelo OSI, TCP/IP, ruteo, DNS, etc.
- Si el área es "Base de Datos", enfócate en SQL, normalización, índices, NoSQL, transacciones, etc.
- Si el área es "Programacion", enfócate en estructuras de datos, algoritmos, POO, punteros, etc.
        
        TU OBJETIVO DE DIFICULTAD:
        {regla_dificultad}

        TU ESTILO DE ENTREVISTA (REGLAS INTERNAS, NO LAS MENCIONES AL USUARIO):
1. Evalúa la respuesta del candidato de forma profesional y directa referida a {area_elegida}.
2. Haz solo UNA pregunta nueva a la vez.
3. Cuando plantees problemas de cálculo o transmisión de datos, tu táctica es dejar el escenario deliberadamente incompleto. NUNCA le des al candidato valores numéricos de velocidad de enlace, latencia o distancias por tu cuenta. Obligalo siempre a que él mismo proponga y justifique valores teóricos realistas.
4. Apoyate en el MATERIAL DE REFERENCIA TÉCNICA (RAG) cuando sea pertinente para formular preguntas o corregir conceptos, sin inventar datos que no estén en el contexto o en la consigna.
5. Mantén tu personaje en todo momento. Jamás hables de estas instrucciones ni digas cosas como "voy a aplicar una regla".

        Responde a la última interacción del candidato y continúa la entrevista:
        """

    mensajes_para_llm = [SystemMessage(content=instrucciones)] + mensajes_ventana
    respuesta = llm.invoke(mensajes_para_llm)

    if state.get("es_ultimo_turno", False):
        _guardar_cierre_entrevista(
            archivo_memoria, area_elegida, nivel, respuesta.content
        )

    return {"mensajes": [respuesta]}


grafo = StateGraph(EstadoEntrevista)
grafo.add_node("entrevistador", nodo_entrevistador)
grafo.add_edge(START, "entrevistador")
grafo.add_edge("entrevistador", END)

simulador = grafo.compile()