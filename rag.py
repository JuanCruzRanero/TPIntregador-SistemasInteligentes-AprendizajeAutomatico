import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

CARPETA_DOCS = "documentos_rag"
MODELO_EMBEDDINGS = "sentence-transformers/all-MiniLM-L6-v2"

_vectorstore = None


def _construir_vectorstore():
    if not os.path.exists(CARPETA_DOCS):
        return None

    loader = DirectoryLoader(
        CARPETA_DOCS,
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=False,
    )
    documentos = loader.load()
    if not documentos:
        return None

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=80,
        separators=["\n## ", "\n- ", "\n", " ", ""],
    )
    chunks = splitter.split_documents(documentos)
    if not chunks:
        return None

    embeddings = HuggingFaceEmbeddings(model_name=MODELO_EMBEDDINGS)
    return FAISS.from_documents(chunks, embeddings)


def obtener_vectorstore():
    global _vectorstore
    if _vectorstore is None:
        _vectorstore = _construir_vectorstore()
    return _vectorstore


def buscar_contexto_rag(consulta: str, area: str = "", k: int = 2, max_chars: int = 1200) -> str:
    vs = obtener_vectorstore()
    if vs is None:
        return ""

    query = f"{area}: {consulta}".strip(": ")
    docs = vs.similarity_search(query, k=k)
    if not docs:
        return ""

    fragmentos = []
    total_chars = 0
    for doc in docs:
        fuente = os.path.basename(doc.metadata.get("source", "apunte"))
        texto = doc.page_content.strip()
        bloque = f"[{fuente}] {texto}"
        if total_chars + len(bloque) > max_chars:
            restante = max_chars - total_chars
            if restante > 100:
                fragmentos.append(bloque[:restante] + "...")
            break
        fragmentos.append(bloque)
        total_chars += len(bloque)

    return "\n".join(fragmentos)


if __name__ == "__main__":
    print(buscar_contexto_rag("Diferencia entre TCP y UDP y modelo OSI", area="Redes", k=2))