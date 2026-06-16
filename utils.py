import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore

load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = os.getenv("PINECONE_INDEX_NAME")
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

def get_vectorstore():
    index = pc.Index(index_name)
    return PineconeVectorStore(index=index, embedding=embeddings)

def get_indexed_documents():
    """Query Pinecone to get list of unique uploaded documents."""
    try:
        vectorstore = get_vectorstore()
        docs = vectorstore.similarity_search("document", k=100)
        sources = list(set(
            doc.metadata.get("source", "unknown")
            for doc in docs
            if doc.metadata.get("source", "unknown") != "unknown"
        ))
        return sorted(sources)
    except:
        return []

def answer_question(question):
    vectorstore = get_vectorstore()
    docs = vectorstore.similarity_search(question, k=3)

    context = "\n\n".join(doc.page_content for doc in docs)
    sources = list(set(
        f"Page {int(doc.metadata.get('page', 0)) + 1} — {doc.metadata.get('source', 'unknown')}"
        for doc in docs
    ))

    prompt = ChatPromptTemplate.from_template("""
Answer the question based only on the context below.
If you don't know the answer, say "I don't know."

Context:
{context}

Question: {question}
""")

    llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0.0)
    chain = prompt | llm
    response = chain.invoke({"context": context, "question": question})

    return {
        "answer": response.content,
        "sources": sources
    }
