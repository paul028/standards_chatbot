import chromadb
from chromadb.utils import embedding_functions
from dspy.retrieve.chromadb_rm import ChromadbRM
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from ingestion.core.config_manager import ConfigManager

config_manager = ConfigManager()
openai_api_key = config_manager.get("openai_token")
# initialize embeddings model
def inference_embeddings_model(api_key=openai_api_key):
    embeddings_model = embedding_functions.OpenAIEmbeddingFunction(api_key=api_key)

    return embeddings_model


def ingestion_embeddings_model(api_key=openai_api_key):
    embeddings_model = OpenAIEmbeddings(api_key=api_key)
    return embeddings_model


# function for adding new embeddings to the vector database
def vector_index(documents, 
                 path,
                 collection_name,
                 embeddings_model):
    
    chroma_client = chromadb.PersistentClient(path=path)

    index = Chroma.from_documents(
        documents=documents,
        embedding=embeddings_model,
        client=chroma_client,
        persist_directory=path,
        collection_name=collection_name,
    )
    return index


def initialize_retriever_model(
    vector_db_name="vector_db_resources",
    path="./../vector_db_resources",
    embeddings_model=inference_embeddings_model(),
    k=5,
):
    retriever_model = ChromadbRM(
        collection_name=vector_db_name,
        persist_directory=path,
        embedding_function=embeddings_model,
        k=5,
    )
    return retriever_model
