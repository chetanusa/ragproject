from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.chat_models import ChatOllama


# ✅ STORE DOCUMENTS
def store_in_db(docs):
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = Chroma.from_documents(
        docs,
        embeddings,
        persist_directory="db"
    )

    db.persist()


# ✅ QUERY DOCUMENTS
def query_db(question):
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = Chroma(
        persist_directory="db",
        embedding_function=embeddings
    )

    docs_with_scores = db.similarity_search_with_score(question, k=5)

    docs = [doc for doc, score in docs_with_scores if score < 0.8]

    if not docs:
        return "No relevant information found."

    context = "\n\n".join([
        f"Source: {doc.metadata.get('source')}\nContent: {doc.page_content}"
        for doc in docs
    ])

    llm = ChatOllama(model="llama3")

    prompt = f"""
You are a strict assistant.

Answer ONLY using the context below.

Rules:
- Do NOT add extra information
- Do NOT assume anything
- If answer is not in context, say: "Not found in context"

Context:
{context}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)

    return response.content