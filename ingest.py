import os
from dotenv import load_dotenv
import tiktoken
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore

load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = os.getenv("PINECONE_INDEX_NAME")
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

tokenizer = tiktoken.get_encoding("p50k_base")

def tiktoken_len(text):
    tokens = tokenizer.encode(text, disallowed_special=())
    return len(tokens)

def load_and_chunk(pdf_path, filename):
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()
    for page in pages:
        page.metadata["source"] = filename
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=20,
        length_function=tiktoken_len,
        separators=["\n\n", "\n", " ", ""]
    )
    return splitter.split_documents(pages)

def ingest_pdf(pdf_path, filename=None):
    if filename is None:
        filename = os.path.basename(pdf_path)
    chunks = load_and_chunk(pdf_path, filename)
    index = pc.Index(index_name)
    vectorstore = PineconeVectorStore(index=index, embedding=embeddings)
    vectorstore.add_documents(chunks)
    print(f"Ingested {len(chunks)} chunks from {filename}")
    return vectorstore

def delete_document(filename):
    index = pc.Index(index_name)
    index.delete(filter={"source": filename})
    print(f"Deleted all vectors for {filename}")
