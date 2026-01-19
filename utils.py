import os
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

# Constants
INDEX_PATH = "data/faiss_index"
EMBEDDING_MODEL = "llama3.2" # Using llama3.2 for embeddings too usually works, or 'nomic-embed-text'
LLM_MODEL = "llama3.2"

def load_document(file_path):
    """
    Load a PDF or Text file and return its content as documents.
    """
    if file_path.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    elif file_path.endswith(".txt"):
        loader = TextLoader(file_path, encoding="utf-8")
    else:
        raise ValueError("Unsupported file type")
    
    return loader.load()

def get_vectorstore():
    """
    Load the vector store from disk if it exists.
    """
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    if os.path.exists(INDEX_PATH):
        try:
            return FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        except Exception as e:
            print(f"Error loading index: {e}")
            return None
    return None

def update_vectorstore(documents):
    """
    Update (or create) the vector store with new documents.
    """
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    
    # Split text
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = text_splitter.split_documents(documents)
    
    if os.path.exists(INDEX_PATH):
        vectorstore = FAISS.load_local(INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
        vectorstore.add_documents(chunks)
    else:
        vectorstore = FAISS.from_documents(chunks, embeddings)
    
    vectorstore.save_local(INDEX_PATH)
    return vectorstore

def get_rag_chain():
    """
    Initialize RAG chain with Ollama.
    """
    llm = ChatOllama(model=LLM_MODEL)
    vectorstore = get_vectorstore()
    
    if not vectorstore:
        return None
        
    retriever = vectorstore.as_retriever()
    
    prompt = ChatPromptTemplate.from_template("""
    Answer the following question based ONLY on the provided context. 
    If you don't know the answer from the context, say that you don't know.
    
    <context>
    {context}
    </context>
    
    Question: {input}
    """)
    
    document_chain = create_stuff_documents_chain(llm, prompt)
    retrieval_chain = create_retrieval_chain(retriever, document_chain)
    
    return retrieval_chain
