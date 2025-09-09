from typing import Any, List  # For type hinting

import chromadb
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI

from core.config_manager import (
    ConfigManager,
) 
from utils.lib.app_logger import logger as app_logger

# --- Configuration Loading ---
# Load configuration settings from the central config.yaml file
config_manager = ConfigManager()

# Retrieve API key for OpenAI embeddings
openai_api_key = config_manager.get("openai_token")

if not openai_api_key:
    app_logger.critical(
        "OpenAI API token not found in config.yaml. Please set 'openai_token'."
    )
    # In a production app, you might raise an error or exit here if this is critical.

def initialize_llm(model_name: str = "gpt-4o-mini", 
                   temperature: float = 0.5):
    """
    Initializes a ChatOpenAI model with specified parameters.

    Args:
        model_name (str): The name of the OpenAI model to use. Defaults to 'gpt-4o-mini'.
        temperature (float): Controls the randomness of the model's output. Defaults to 0.0.

    Returns:
        ChatOpenAI: An initialized ChatOpenAI model.
    """
    app_logger.info(f"Initializing LLM with model: {model_name}, temperature: {temperature}")
    llm = ChatOpenAI(model=model_name, 
                     temperature=temperature,
                     api_key=openai_api_key)  # Use the OpenAI API key from config
    return llm
def initialize_retriever(vectorstore, k):
    """
    Initializes a retriever model from a given vector store.

    Args:
        vectorstore (Chroma): The vector store instance containing indexed documents.

    Returns:
        Chroma: The initialized retriever model.
    """
    app_logger.info("Initializing retriever model from vector store.")
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    return retriever


# --- Embedding Model Initialization Functions ---


def ingestion_embeddings_model(api_key: str = openai_api_key) -> OpenAIEmbeddings:
    """
    Initializes and returns an OpenAI embedding model for LangChain's `Chroma.from_documents`
    function, used during the ingestion process.

    This function uses `langchain_openai.OpenAIEmbeddings`, which is tailored for
    LangChain's document loading and indexing workflows.

    Args:
        api_key (str): The API key for authenticating with the OpenAI embedding service.
                       Defaults to the 'openai_token' loaded from config.yaml.

    Returns:
        OpenAIEmbeddings: An initialized OpenAI Embeddings model compatible with LangChain.

    Raises:
        ValueError: If the API key is missing.
    """
    if not api_key:
        app_logger.error(
            "API key is required to initialize ingestion embeddings model."
        )
        raise ValueError(
            "API key cannot be empty for ingestion embeddings model initialization."
        )

    app_logger.info("Initializing ingestion embeddings model (for document indexing).")
    embeddings_model = OpenAIEmbeddings(api_key=api_key)
    return embeddings_model


# load vector db
def load_vector_db(
    path,
    collection_name,
    embedding_function=ingestion_embeddings_model(api_key=openai_api_key),
):
    vectorstore = Chroma(
        persist_directory=path,
        collection_name=collection_name,
        embedding_function=embedding_function,  # Use the ingestion embeddings model for indexing
    )
    return vectorstore


# --- Vector Database Indexing Function ---


def vector_index(
    documents: List[Any],  # Type Hint for LangChain Document objects
    path: str,
    collection_name: str,
    embeddings_model: Any,  # Type Hint for LangChain's OpenAIEmbeddings
) -> Chroma:
    """
    Indexes a list of LangChain Document objects into a ChromaDB persistent vector store.

    This function connects to a ChromaDB client, creates or retrieves a specified
    collection, and then adds the provided documents to it, converting them into
    embeddings using the given embeddings model.

    Args:
        documents (List[Any]): A list of LangChain Document objects to be indexed.
                               Each document should have `page_content` and `metadata`.
        path (str): The directory path where the ChromaDB persistent client will store its data.
        collection_name (str): The name of the collection within the ChromaDB instance
                               where the documents will be stored.
        embeddings_model (Any): An initialized embeddings model (e.g., from `ingestion_embeddings_model`)
                                to convert documents into vector embeddings.

    Returns:
        Chroma: The ChromaDB vector store instance, providing an interface to the indexed data.
    """
    app_logger.info(
        f"Starting vector indexing into collection '{collection_name}' at path '{path}'..."
    )
    try:
        # Initialize a persistent ChromaDB client.
        # This will either load an existing database at the path or create a new one.
        chroma_client = chromadb.PersistentClient(path=path)
        app_logger.debug("ChromaDB PersistentClient initialized.")

        # Use LangChain's Chroma.from_documents to embed and add documents to the collection.
        # This handles the creation of the collection if it doesn't exist.
        index = Chroma.from_documents(
            documents=documents,
            embedding=embeddings_model,  # Use the embeddings model for indexing
            client=chroma_client,
            persist_directory=path,  # This parameter ensures persistence with the client
            collection_name=collection_name,
        )
        app_logger.info(
            f"Successfully indexed {len(documents)} documents into collection '{collection_name}'."
        )
        return index

    except Exception as e:
        app_logger.error(
            f"Error during vector indexing for collection '{collection_name}': {e}",
            exc_info=True,
        )
        raise  # Re-raise the exception after logging