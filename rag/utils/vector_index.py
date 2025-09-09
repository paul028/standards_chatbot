import chromadb
from chromadb.utils import embedding_functions
from dspy.retrieve.chromadb_rm import ChromadbRM
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from core.config_manager import ConfigManager # Assuming this path is correct for config_manager
from utils.lib.app_logger import logger as app_logger
from typing import List, Any # For type hinting



# --- Configuration Loading ---
# Load configuration settings from the central config.yaml file
config_manager = ConfigManager()

# Retrieve API key for OpenAI embeddings
openai_api_key = config_manager.get("openai_token")
if not openai_api_key:
    app_logger.critical("OpenAI API token not found in config.yaml. Please set 'openai_token'.")
    # In a production app, you might raise an error or exit here if this is critical.


# --- Embedding Model Initialization Functions ---

def inference_embeddings_model(api_key: str = openai_api_key) -> embedding_functions.OpenAIEmbeddingFunction:
    """
    Initializes and returns an OpenAI embedding function specifically for ChromaDB's internal use
    during retrieval.

    This function uses `chromadb.utils.embedding_functions.OpenAIEmbeddingFunction`, which is
    designed to integrate directly with ChromaDB for query embedding during retrieval
    when using `ChromadbRM` or `chromadb.get_collection`.

    Args:
        api_key (str): The API key for authenticating with the OpenAI embedding service.
                       Defaults to the 'openai_token' loaded from config.yaml.

    Returns:
        embedding_functions.OpenAIEmbeddingFunction: An initialized OpenAI embedding function
                                                      compatible with ChromaDB.

    Raises:
        ValueError: If the API key is missing.
    """
    if not api_key:
        app_logger.error("API key is required to initialize inference embeddings model.")
        raise ValueError("API key cannot be empty for inference embeddings model initialization.")
    
    app_logger.info("Initializing inference embeddings model (for retrieval queries).")
    embeddings_model = embedding_functions.OpenAIEmbeddingFunction(api_key=api_key)
    return embeddings_model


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
        app_logger.error("API key is required to initialize ingestion embeddings model.")
        raise ValueError("API key cannot be empty for ingestion embeddings model initialization.")

    app_logger.info("Initializing ingestion embeddings model (for document indexing).")
    embeddings_model = OpenAIEmbeddings(api_key=api_key)
    return embeddings_model


# --- Vector Database Indexing Function ---

def vector_index(
    documents: List[Any], # Type Hint for LangChain Document objects
    path: str,
    collection_name: str,
    embeddings_model: Any # Type Hint for LangChain's OpenAIEmbeddings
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
    app_logger.info(f"Starting vector indexing into collection '{collection_name}' at path '{path}'...")
    try:
        # Initialize a persistent ChromaDB client.
        # This will either load an existing database at the path or create a new one.
        chroma_client = chromadb.PersistentClient(path=path)
        app_logger.debug("ChromaDB PersistentClient initialized.")

        # Use LangChain's Chroma.from_documents to embed and add documents to the collection.
        # This handles the creation of the collection if it doesn't exist.
        index = Chroma.from_documents(
            documents=documents,
            embedding=embeddings_model, # Use the embeddings model for indexing
            client=chroma_client,
            persist_directory=path, # This parameter ensures persistence with the client
            collection_name=collection_name,
        )
        app_logger.info(f"Successfully indexed {len(documents)} documents into collection '{collection_name}'.")
        return index

    except Exception as e:
        app_logger.error(f"Error during vector indexing for collection '{collection_name}': {e}", exc_info=True)
        raise # Re-raise the exception after logging


# --- Retriever Model Initialization Function ---

def initialize_retriever_model(
    vector_db_name: str, # This should be the collection_name used during ingestion
    path: str = "./../vector_db_resources",
    embeddings_model: embedding_functions.OpenAIEmbeddingFunction = None, # Allow passing, or initialize internally
    k: int = 5,
) -> ChromadbRM:
    """
    Initializes and returns a DSPy ChromaDB Retrieval Model (RM).

    This model is used by DSPy programs to perform similarity searches
    against the vector database and retrieve relevant document passages.

    Args:
        vector_db_name (str): The name of the collection within the ChromaDB instance
                              from which to retrieve documents. This must match the
                              `collection_name` used during `vector_index`.
        path (str): The directory path to the ChromaDB persistent client.
                    Defaults to "./../vector_db_resources".
        embeddings_model (embedding_functions.OpenAIEmbeddingFunction, optional):
                          An initialized embedding function for ChromaDB. If None,
                          `inference_embeddings_model()` will be called.
        k (int): The number of top-k most relevant passages to retrieve for a given query.
                 Defaults to 5.

    Returns:
        ChromadbRM: An initialized DSPy ChromaDB Retrieval Model instance.

    Raises:
        ValueError: If `vector_db_name` is empty.
        Exception: For any other errors during retriever model initialization.
    """
    if not vector_db_name:
        app_logger.error("Vector database collection name ('vector_db_name') cannot be empty for retriever initialization.")
        raise ValueError("vector_db_name is required for retriever model initialization.")

    app_logger.info(f"Initializing DSPy ChromaDB Retrieval Model for collection '{vector_db_name}' at path '{path}' with k={k}.")
    
    # Initialize inference embeddings model if not provided.
    # This is used by the retriever to embed incoming queries.
    if embeddings_model is None:
        app_logger.debug("Embeddings model not provided for retriever, initializing inference model.")
        embeddings_model = inference_embeddings_model() # Calls the function defined above

    try:
        retriever_model = ChromadbRM(
            collection_name=vector_db_name,
            persist_directory=path, # Path to the persistent ChromaDB directory
            embedding_function=embeddings_model, # Embeddings for query transformation
            k=k, # Number of top passages to retrieve
        )
        app_logger.info("DSPy ChromaDB Retrieval Model initialized successfully.")
        return retriever_model
    except Exception as e:
        app_logger.error(f"Error initializing DSPy ChromaDB Retrieval Model: {e}", exc_info=True)
        raise # Re-raise the exception after logging
