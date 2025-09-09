# Ingestion Feature

This directory contains the core script and supporting utilities for ingesting documentation, specifically Zendesk articles, into a vector database. This process involves retrieving articles, cleaning and chunking their content, and then embedding and storing them for efficient retrieval in a RAG (Retrieval Augmented Generation) system.

---

## Overview

The `ingest_pipeline.py` script orchestrates the entire ingestion process. It uses configuration settings from `config.yaml` to connect to Zendesk, download articles, process them into manageable chunks, and then store these chunks in a local vector database.

Additionally, this feature includes a Streamlit application (`chromadb_viewer.py`) to easily view and manage the collections and documents within your ChromaDB instance.

---

## Project Structure

The key components involved in this feature are:

* **`src/scripts/ingestion/ingest_pipeline.py`**: The main script that runs the entire ingestion workflow.
* **`src/scripts/ingestion/chromadb_viewer.py`**: A Streamlit application for viewing and managing ChromaDB collections.
* **`src/scripts/ingestion/core/config_manager.py`**: A utility class responsible for loading and managing configuration variables from `config.yaml`.
* **`src/scripts/ingestion/utils/lib/app_logger.py`**: A dedicated logging module to provide consistent and detailed logs for the application.
* **`src/scripts/ingestion/utils/lib/zendesk_download.py`**: Handles the retrieval of articles from the Zendesk Help Center API and saves them locally as HTML files.
* **`src/scripts/ingestion/utils/lib/document_chunker.py`**: Processes the downloaded HTML files, extracts text, and splits them into smaller, overlapping chunks suitable for embedding.
* **`src/scripts/ingestion/utils/vector_index.py`**: Manages the creation, updating, and interaction with the local vector database, including the embedding model.
* **`src/scripts/ingestion/config.yaml`**: The central configuration file for all API tokens, paths, and ingestion parameters.

---

## Setup and Installation

Before running the ingestion pipeline or the ChromaDB viewer, you'll need to set up your Python environment and configure your API keys and paths.

### 1. Install Dependencies

Navigate to the `/src/scripts/ingestion` directory and install the required Python libraries:

```bash
cd src/scripts/ingestion
pip install -r requirements.txt
```

### 2. Update `config.yaml`

The `config.yaml` file, located inside   `src/scripts/ingestion`, contains all the necessary parameters for the ingestion process.

**Example `config.yaml`:**

```yaml
openai_token: "YOUR_OPENAI_API_KEY" # Replace with your OpenAI API Key
zendesk_token: "YOUR_ZENDESK_API_TOKEN"   # Replace with your Zendesk API Token
zendesk_user_email: "your.email@example.com" # Replace with your Zendesk user email
zendesk_subdomain: "https://support.Engineeringstandard.com" # Replace with your Zendesk subdomain
zendesk_htmls_path: "./../../zendesk_htmls" # Path to save downloaded Zendesk HTMLs (relative to project root)
language: "en-us"                      # Language of Zendesk articles to retrieve (e.g., "en-us", "en")
chunk_size: 2000                       # Maximum size of text chunks
overlap_size: 500                      # Overlap between consecutive text chunks
vector_db_path: "./../../vector_db_resources" # Path to store the vector database (relative to project root)
collection_name: "Engineeringstandard_zendesk"   # Name of the collection in the vector database
```

**Important:** **Replace the placeholder values** (e.g., `YOUR_OPENAI_API_KEY`, `YOUR_ZENDESK_API_TOKEN`, `your_subdomain`) with your actual credentials and desired paths.

---

## How to Run

### 1. Run the Ingestion Pipeline

This will download articles, chunk them, and store them in your vector database.

1.  **Navigate to the `/src` directory**:

    ```bash
    cd /path/to/your/project/src/scripts
    ```

2.  **Execute the `ingest_pipeline.py` script**:

    ```bash
    python -m ingestion.ingest_pipeline
    ```

**Execution Flow:**

The `ingest_pipeline.py` script performs these actions:

1.  **Loads Configuration**: It retrieves all settings from your `config.yaml`.
2.  **Retrieves Zendesk Articles**: It connects to your Zendesk Help Center, downloads all articles for the specified language, and saves them as HTML files in the `zendesk_htmls_path` directory.
3.  **Processes and Ingests Documents**:
    * It iterates through each downloaded HTML file.
    * For each file, it **chunks** the content into smaller pieces based on the `chunk_size` and `overlap_size` defined in your configuration.
    * These chunks are then **embedded** using the OpenAI embeddings model.
    * Finally, the embeddings and original text chunks are **ingested** into the vector database located at `vector_db_path` under the specified `collection_name`.
4.  **Logging**: All steps are logged to your console and to a file named `ingestion.log` located in the `logs/` directory at the project root (`./logs/ingestion.log`). This provides detailed information about the progress, warnings, and any errors encountered.

### 2. View and Manage ChromaDB Collections

After ingesting data, you can use the Streamlit viewer to inspect and manage your ChromaDB collections.

1.  **Navigate to the `/src` directory**:

    ```bash
    cd /path/to/your/project/src
    ```

2.  **Run the Streamlit application**:

    ```bash
    streamlit run ingestion/chromadb_viewer.py
    ```

    This command will open a new tab in your web browser displaying the Streamlit application. You will see a table listing all documents across your ChromaDB collections, along with options to select and delete rows.

---

## Logging

The ingestion pipeline incorporates a robust logging system. All messages are displayed in your console and saved to a log file.

* **Console Output**: Provides real-time updates and important messages as the script runs.
* **Log File**: `logs/ingestion.log` contains detailed timestamps, logger names, and potentially full error tracebacks, which are invaluable for debugging.

---

## Troubleshooting

* **`FileNotFoundError` or `Error: Configuration file './../config.yaml' not found.`**: Double-check that your `config.yaml` is in the correct location (project root) and that the path specified in `config_manager.py` is accurate.
* **`Missing Zendesk configuration details`**: Ensure all required fields (`zendesk_token`, `zendesk_user_email`, `zendesk_subdomain`, `language`, `zendesk_htmls_path`) are correctly filled in `config.yaml`.
* **`Failed to retrieve articles with error`**: Verify your Zendesk API token, user email, and subdomain. Also, confirm your Zendesk API token has the necessary permissions. Check your internet connection.
* **`Error during chunking or ingestion`**: Review the `ingestion.log` file for detailed stack traces to pinpoint the specific issue (e.g., malformed HTML, problems with the OpenAI API key, or vector database issues).
* **`No HTML files found`**: Confirm that Zendesk articles were successfully downloaded into the `zendesk_htmls_path` directory.
* **`streamlit run` command not found**: Ensure Streamlit is installed (`pip install streamlit`).
* **Error viewing vector databases in Streamlit**: Check the console where you ran the `streamlit run` command for any errors. Ensure the `vector_db_path` in your `config.yaml` is correct and accessible.
```