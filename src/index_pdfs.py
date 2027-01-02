
import os
import glob

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

docs = []

for file in glob.glob("docs/*.pdf"):
    docs.extend(PyPDFLoader(file).load())

print("PDF pages loaded:", len(docs))

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

chunks = splitter.split_documents(docs)

print("Text chunks:", len(chunks))

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = Chroma(
    collection_name="ai_research",
    embedding_function=embeddings,
    persist_directory="chroma_db"
)

for i in range(0, len(chunks), 100):
    db.add_documents(chunks[i:i+100])
    print("Indexed:", min(i+100, len(chunks)), "/", len(chunks))

print("ChromaDB indexing complete!")
