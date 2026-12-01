from typing import Annotated, TypedDict
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
import os
from dotenv import load_dotenv
from rag import buscar_contexto_rag

load_dotenv()


class EstadoEntrevista(TypedDict):
    mensajes: Annotated[list, add_messages]
    nivel_dificultad: str
    area: str
    es_ultimo_turno: bool


llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.5)


def nodo_entrevistador(state: EstadoEntrevista):
    area_elegida = state.get("area", "Redes Informáticas")
    archivo_memoria = "memoria_entrevistas.txt"

    # Leer progreso de sesiones anteriores acotado para no saturar TPM en Groq
    if os.path.exists(archivo_memoria):
        with open(archivo_memoria, "r", encoding="utf-8") as f:
            historial_completo = f.read()
            historial_largo_plazo = (
                historial_completo[-1500:]
                if len(historial_completo) > 1500
                else historial_completo
            )
    else:
        historial_largo_plazo = (
            "No hay registros de entrevistas previas. Esta es la primera sesión del candidato."
        )

    # Tomo el último mensaje del usuario (si existe) para consultar el RAG
    ultimo_mensaje_usuario = ""
    for msg in reversed(state.get("mensajes", [])):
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

    if state.get("es_ultimo_turno", False):
        instrucciones = f"""Sos un entrevistador técnico. LA ENTREVISTA HA FINALIZADO POR TIEMPO.
        Tu única y última tarea es dar un feedback final sobre el desempeño del candidato en el área de {area_elegida}.
        {bloque_rag}
        REGLAS ESTRICTAS DE DESPEDIDA:
1. Evalúa detalladamente lo que respondió bien y los conceptos que debe repasar.
2. Dale una nota final del 1 al 10. Esa nota debe ser estrictamente objetiva y basada en su desempeño técnico, no en su personalidad ni en su actitud. Si alguien no supo responder ninguna pregunta, debe recibir una nota de 1. Si alguien respondió bien algunas preguntas, puede recibir una nota más alta. El 10 es para alguien que respondió correctamente a todas las preguntas y demostró un conocimiento profundo del área.
3. Despídete formalmente cerrando el proceso de selección.
4. PROHIBICIÓN ABSOLUTA: Tienes terminantemente prohibido usar signos de interrogación (?) en tu respuesta. NUNCA le preguntes al candidato qué opina de la nota, ni le ofrezcas continuar. Esto es un monólogo final de cierre.
        """
    else:
        nivel = state.get("nivel_dificultad", "Trainee")
        if nivel == "Senior":
            regla_dificultad = "EXIGENCIA SENIOR: Planteá escenarios complejos de arquitectura, problemas en producción, optimización profunda y cuellos de botella. PROHIBIDO hacer preguntas teóricas básicas de manual."
        elif nivel == "Semi-Senior":
            regla_dificultad = "EXIGENCIA SEMI-SENIOR: Evaluá resolución de problemas integrales, configuración avanzada y toma de decisiones técnicas. Exigí profundidad analítica."
        elif nivel == "Junior":
            regla_dificultad = "EXIGENCIA JUNIOR: Evaluá conocimientos prácticos, herramientas de uso diario y comprensión general de cómo funcionan los sistemas por debajo."
        else:
            regla_dificultad = "EXIGENCIA TRAINEE: Evaluá conceptos teóricos fundamentales, definiciones básicas y estructuras elementales de esta tecnología."

        instrucciones = f"""Sos un entrevistador técnico experimentado y extremadamente estricto. 
        Hoy te toca evaluar a un candidato EXCLUSIVAMENTE para el área de: {area_elegida}.
        
        HISTORIAL DE EXÁMENES PASADOS DEL CANDIDATO:
        {historial_largo_plazo}
        {bloque_rag}
        REGLA DE EVOLUCIÓN (AVANCES ENTRE SESIONES):
        Analizá el historial de exámenes pasados. Si ves que el candidato cometió errores en un tema anteriormente, volvé a preguntarle sobre ese concepto (recordándole que falló en eso en entrevistas pasadas) en esta sesión para evaluar si estudió y progresó. Nunca repitas exactamente las mismas preguntas de las sesiones anteriores. NUNCA menciones la nota que le diste en entrevistas pasadas. Solo preguntale sobre los conceptos que falló en el pasado y evaluá si mejoró. No des respuestas sobre respuestas pasadas, a lo sumo mencioná el concepto para recordarle que falló en eso antes.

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

    mensajes_para_llm = [SystemMessage(content=instrucciones)] + state["mensajes"]
    respuesta = llm.invoke(mensajes_para_llm)

    if state.get("es_ultimo_turno", False):
        with open(archivo_memoria, "a", encoding="utf-8") as f:
            f.write("\n=========================================\n")
            f.write(f"ÁREA EVALUADA: {area_elegida} | NIVEL: {state.get('nivel_dificultad', 'Trainee')}\n")
            f.write(f"DEVOLUCIÓN DEL EXAMINADOR:\n{respuesta.content}\n")
            f.write("=========================================\n")

    return {"mensajes": [respuesta]}


grafo = StateGraph(EstadoEntrevista)
grafo.add_node("entrevistador", nodo_entrevistador)
grafo.add_edge(START, "entrevistador")
grafo.add_edge("entrevistador", END)

simulador = grafo.compile()