import os
import logging # Import logging module for levels

# Import the logger instance from your new module
from ingestion.utils.lib.app_logger import logger as app_logger 

# Assuming these imports are correct based on your project structure
from ingestion.utils.lib.document_chunker import chunk_documents
from ingestion.utils.lib.zendesk_download import retrieve_zendesk_articles
from ingestion.utils.vector_index import vector_index, ingestion_embeddings_model
from ingestion.core.config_manager import ConfigManager


# Initialize Config Manager and retrieve settings
config_manager = ConfigManager()
openai_api_key = config_manager.get("openai_token")
vector_db_path = config_manager.get("vector_db_path")
collection_name = config_manager.get("collection_name")
zendesk_htmls_path = config_manager.get("zendesk_htmls_path")

# Check if essential configurations are available
if not all([openai_api_key, vector_db_path, collection_name, zendesk_htmls_path]):
    app_logger.critical("One or more essential configuration variables are missing. Exiting.")
    exit(1) # Exit the script if critical config is missing

app_logger.info("Configuration loaded successfully.")
app_logger.debug(f"Vector DB Path: {vector_db_path}, Collection Name: {collection_name}") # Use debug for sensitive or verbose info



# Retrieve Zendesk articles
app_logger.info("Attempting to retrieve Zendesk articles...")
try:
    retrieve_zendesk_articles()
    app_logger.info("Zendesk articles retrieved successfully.")
except Exception as e:
    app_logger.error(f"Failed to retrieve Zendesk articles: {e}", exc_info=True) # exc_info=True adds stack trace
    # Decide if you want to exit here or continue with existing files
    # exit(1)


def ingest_documents(file: str):
    """
    Chunks a given document file and ingests it into the vector index.

    Args:
        file (str): The path to the document file (e.g., HTML).
    """
    app_logger.info(f"Starting ingestion process for file: {os.path.basename(file)}")
    try:
        chunks = chunk_documents(file) # Your chunk_documents function already has internal logging
        
        if not chunks:
            app_logger.warning(f"No chunks generated for {os.path.basename(file)}. Skipping ingestion.")
            return

        app_logger.info(f"Generated {len(chunks)} chunks for {os.path.basename(file)}. Proceeding with vector indexing.")
        
        vector_index(documents=chunks,
                     path=vector_db_path,
                     collection_name=collection_name,
                     embeddings_model=ingestion_embeddings_model(api_key=openai_api_key))
        
        app_logger.info(f"Successfully chunked and ingested '{os.path.basename(file)}'.")
    except Exception as e:
        app_logger.error(f"Error during chunking or ingestion of '{os.path.basename(file)}': {e}", exc_info=True)


def find_pdf_files(directory: str):
    """
    Finds all PDF files in a given directory and its subdirectories.

    Args:
        directory (str): The path to the directory.

    Returns:
        list: A list of paths to the PDF files.
    """
    pdf_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(".pdf"):
                pdf_files.append(os.path.join(root, file))
    return pdf_files


# Main loop for processing files
pdf_directory = config_manager.get("pdf_directory") # Add this to your config.yaml

if pdf_directory and os.path.exists(pdf_directory):
    app_logger.info(f"Starting to process PDF files in directory: {pdf_directory}")
    pdf_files = find_pdf_files(pdf_directory)
    if pdf_files:
        for pdf_file in pdf_files:
            app_logger.info(f"Processing file: {os.path.basename(pdf_file)}")
            ingest_documents(pdf_file)
    else:
        app_logger.warning(f"No PDF files found in '{pdf_directory}'.")
else:
    app_logger.warning(f"PDF directory not configured or does not exist: {pdf_directory}")

app_logger.info("Document ingestion process completed.")