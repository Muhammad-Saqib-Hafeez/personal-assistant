import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from app.core.config import settings

def get_retriever():
    
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
    
    vectorstore = PineconeVectorStore(
        index_name=settings.PINECONE_INDEX,
        embedding=embeddings,
        pinecone_api_key=settings.PINECONE_API_KEY
    )
    
    return vectorstore.as_retriever(search_kwargs={"k": 3})