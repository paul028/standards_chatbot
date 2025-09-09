import os
from bs4 import BeautifulSoup # Import BeautifulSoup to parse HTML directly
import re # For regular expressions if needed for more complex parsing

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import UnstructuredHTMLLoader, PyPDFLoader
from langchain.schema import Document # Explicitly import Document for type hinting

# Import the logger instance from your app_logger module
from ingestion.utils.lib.app_logger import logger as app_logger

# Assuming ConfigManager is accessible from this path
from ingestion.core.config_manager import ConfigManager


def chunk_documents(filepath: str) -> list[Document]:
    """
    Loads content from an HTML or PDF file, extracts specific metadata, adds them to the document metadata, 
    splits it into smaller chunks, and returns them as LangChain Document objects.

    This function utilizes:
    - ConfigManager to retrieve `chunk_size` and `overlap_size` from 'config.yaml'.
    - UnstructuredHTMLLoader to parse and load HTML content from the given filepath.
    - PyPDFLoader to load PDF content.
    - BeautifulSoup to explicitly extract 'original-url', 'created-at', and 'title' from the HTML.
    - RecursiveCharacterTextSplitter to intelligently break down the loaded documents
      into smaller, manageable chunks suitable for vector indexing.

    Args:
        filepath (str): The absolute or relative path to the file to be processed.

    Returns:
        list[Document]: A list of LangChain Document objects, where each object
                        represents a chunk of text from the original file.
                        Returns an empty list if loading or chunking fails.

    Raises:
        FileNotFoundError: If the specified file does not exist.
        Exception: For any other errors encountered during loading or chunking.
    """
    # Initialize ConfigManager to fetch chunking parameters
    config_manager = ConfigManager()
    chunk_size = config_manager.get("chunk_size")
    chunk_overlap = config_manager.get("overlap_size")

    # Log the retrieved chunking parameters
    if chunk_size is None or chunk_overlap is None:
        app_logger.error("Chunk size or overlap size not found in configuration. Please check config.yaml.")
        return []

    app_logger.info(f"Initialized text splitter with chunk_size={chunk_size}, chunk_overlap={chunk_overlap}.")

    # Configure the RecursiveCharacterTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    try:
        app_logger.info(f"Attempting to load file: {filepath}")
        
        if filepath.endswith(".html"):
            # UnstructuredHTMLLoader processes the HTML file into LangChain Document(s)
            loader = UnstructuredHTMLLoader(filepath)
            initial_documents = loader.load()

            app_logger.info(f"UnstructuredHTMLLoader loaded {len(initial_documents)} initial document(s) from '{os.path.basename(filepath)}'.")

            if not initial_documents:
                app_logger.warning(f"No content was loaded by UnstructuredHTMLLoader from '{os.path.basename(filepath)}'.")
                return []

            # --- Custom Metadata Extraction and Addition for HTML ---
            if initial_documents:
                with open(filepath, 'r', encoding='utf-8') as f:
                    html_content = f.read()
                
                soup = BeautifulSoup(html_content, 'html.parser')

                original_url_meta = soup.find('meta', attrs={'name': 'original-url'})
                if original_url_meta and original_url_meta.get('content'):
                    initial_documents[0].metadata['original_url'] = original_url_meta.get('content')
                    app_logger.debug(f"Extracted 'original_url': {initial_documents[0].metadata['original_url']}")
                else:
                    app_logger.debug(f"'original-url' meta tag not found in {os.path.basename(filepath)}")

                created_at_meta = soup.find('meta', attrs={'name': 'created-at'})
                if created_at_meta and created_at_meta.get('content'):
                    initial_documents[0].metadata['created_at'] = created_at_meta.get('content')
                    app_logger.debug(f"Extracted 'created_at': {initial_documents[0].metadata['created_at']}")
                else:
                    app_logger.debug(f"'created-at' meta tag not found in {os.path.basename(filepath)}")
                
                title_tag = soup.find('title')
                if title_tag and title_tag.get_text(strip=True):
                    initial_documents[0].metadata['title'] = title_tag.get_text(strip=True)
                    app_logger.debug(f"Extracted 'title': {initial_documents[0].metadata['title']}")
                else:
                    app_logger.debug(f"'title' tag not found in {os.path.basename(filepath)}")

                initial_documents[0].metadata['source'] = filepath
        
        elif filepath.endswith(".pdf"):
            loader = PyPDFLoader(filepath)
            initial_documents = loader.load()
            app_logger.info(f"PyPDFLoader loaded {len(initial_documents)} initial document(s) from '{os.path.basename(filepath)}'.")

        else:
            app_logger.warning(f"Unsupported file type: {filepath}. Only .html and .pdf files are supported.")
            return []

        # --- End Custom Metadata Extraction and Addition ---

        app_logger.info("Applying RecursiveCharacterTextSplitter to break documents into chunks...")
        
        # Split the loaded document(s) into smaller chunks
        chunked_documents = text_splitter.split_documents(initial_documents)
        
        app_logger.info(f"Successfully generated {len(chunked_documents)} chunks from '{os.path.basename(filepath)}'.")

        # Optional: Log metadata of first few chunks to verify
        for i, chunk in enumerate(chunked_documents[:min(3, len(chunked_documents))]):
            app_logger.debug(f"Chunk {i+1} metadata: {chunk.metadata}")

        return chunked_documents

    except FileNotFoundError:
        app_logger.error(f"File not found at '{filepath}'. Please ensure the path is correct.", exc_info=True)
        return []
    except Exception as e:
        app_logger.error(f"An unexpected error occurred while processing '{os.path.basename(filepath)}': {e}", exc_info=True)
        return []
