import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from app.core.config import settings

def ingest_data():
    print("--- 1. Loading Knowledge Base ---")
    # We use Markdown splitter to respect your headers (# Section 1)
    markdown_path = "app/data/knowledge_base.md"
    with open(markdown_path, "r", encoding="utf-8") as f:
        text = f.read()

    headers_to_split_on = [
        ("#", "Section"),
        ("##", "Topic"),
    ]
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
    docs = splitter.split_text(text)

    print(f"--- 2. Generating Embeddings for {len(docs)} chunks ---")
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")

    print("--- 3. Upserting to Cloud Vector DB (Pinecone) ---")
    # This automatically pushes data to the cloud
    PineconeVectorStore.from_documents(
        docs, 
        embeddings, 
        index_name=settings.PINECONE_INDEX
    )
    print("--- SUCCESS: Brain Updated ---")

if __name__ == "__main__":
    ingest_data()