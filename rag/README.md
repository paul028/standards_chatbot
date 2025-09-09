# RAG Demo (Retrieval-Augmented Generation)

This directory contains the Streamlit application for interacting with the Retrieval-Augmented Generation (RAG) system. It provides a simple chat interface where users can ask questions, and the RAG pipeline will retrieve relevant information from your ingested Zendesk articles and generate answers.

---

## Overview

The `rag_demo.py` script powers the Streamlit UI, allowing users to input questions. These questions are then processed by the `process_query` function (located in `utils/rag_helper.py`), which orchestrates the DSPy-based RAG pipeline. The pipeline generates search queries, retrieves relevant content from your ChromaDB vector database, and finally synthesizes an answer using a large language model. The UI also displays the generated queries and the retrieved context passages for transparency.

---

## Prerequisites

Before running this RAG demo, ensure the following steps are already accomplished:

1.  **ChromaDB Vector Database Exists**: You must have already run the ingestion pipeline to populate your ChromaDB with Zendesk articles.
    * If your vector database is **not yet existing**, please follow the instructions in the [Ingestion Feature README](../ingestion/README.md) to set it up.

2.  **Python Version**: This project uses Python version `3.11.5`.

---

## Project Structure

Key components involved in this RAG demo:

* **`src/scripts/rag/rag_demo.py`**: The main Streamlit application script for the RAG UI.
* **`src/scripts/rag/utils/rag_helper.py`**: Contains the `process_query` function, which is the entry point for the RAG pipeline from the UI.
* **`src/scripts/rag/utils/dspy_rag.py`**: Defines the DSPy RAG pipeline (e.g., `RAG` class, `GenerateQuery`, `Answer` signatures).
* **`src/scripts/rag/utils/vector_index.py`**: Handles initialization of embedding models (`inference_embeddings_model`, `ingestion_embeddings_model`) and the DSPy ChromaDB retriever (`initialize_retriever_model`). It also contains `vector_index` for actual data ingestion.
* **`src/scripts/core/config_manager.py`**: Manages loading configuration variables from `config.yaml`.
* **`utils/lib/app_logger.py`**: The centralized logging module for consistent logging across the application.
* **`config.yaml`**: The central configuration file for all API tokens, database paths, and RAG parameters.

---

## Setup and Installation

1.  **Install Dependencies**:
    Navigate to the `/src/scripts/rag` directory and install the required Python libraries.

    ```bash
    cd src/scripts/rag
    pip install -r requirements.txt
    ```
    *Note: The `requirements.txt` should include `streamlit`, `dspy-ai`, `langchain-community`, `langchain-openai`, `chromadb`, `pandas`, `requests`, and `PyYAML`.*

2.  **Update `config.yaml`**:
    The `config.yaml` file, located in your project's root directory (relative path: `./config.yaml` from `src/scripts/rag`), contains all the necessary parameters for the RAG system.

    **Example `config.yaml`:**

    ```yaml
    openai_token: "sk-proj-YOUR_OPENAI_API_KEY" # Replace with your OpenAI API Key
    zendesk_token: "YOUR_ZENDESK_API_TOKEN"   # Replace with your Zendesk API Token (used by ingestion)
    zendesk_user_email: "your.email@example.com" # Replace with your Zendesk user email (used by ingestion)
    zendesk_subdomain: "https://your_subdomain.zendesk.com" # Replace with your Zendesk subdomain (used by ingestion)
    zendesk_htmls_path: "./zendesk_htmls"  # Path to saved Zendesk HTMLs (used by ingestion)
    language: "en-us"                      # Language of Zendesk articles (used by ingestion)
    chunk_size: 2000                       # Maximum size of text chunks (used by ingestion)
    overlap_size: 500                      # Overlap between consecutive text chunks (used by ingestion)
    vector_db_path: "./vector_db_resources" # **Path to your existing vector database**
    collection_name: "Engineeringstandard_zendesk"   # **Name of your collection in the vector database**
    top_k: 5                               # Number of top relevant documents to retrieve for RAG
    ```

    **Important**: Ensure `openai_token`, `vector_db_path`, `collection_name`, and `top_k` are correctly configured. These are crucial for the RAG pipeline to function.

---

## How to Run the RAG Demo

1.  **Navigate to the `/scripts` directory**:
    You **must** run the Streamlit application from the project's `/scripts` directory to ensure correct relative module imports.

    ```bash
    cd /path/to/your/project/scripts
    ```

2.  **Execute the Streamlit application**:

    ```bash
    streamlit run rag/rag_demo.py
    ```

    This command will open a new tab in your default web browser, displaying the Streamlit chat interface.

---

## Usage

* Type your question into the chat input box at the bottom of the page.
* Press Enter or click the "Send" button.
* The assistant will provide an answer.
* You can expand "**Show Queries**" to see the search queries generated by the RAG pipeline.
* You can expand "**Show Context**" to view the specific passages retrieved from the vector database that were used to formulate the answer.

---

## Logging

The RAG demo integrates with the centralized logging system. All messages, including those from DSPy, will be displayed in your console where you ran `streamlit run` and saved to `logs/ingestion.log`.

---

## Troubleshooting

* **`FileNotFoundError` or `Error: Configuration file './../config.yaml' not found.`**: Double-check that your `config.yaml` is in the project root (`/path/to/your/project/`) and that the path in `config_manager.py` is correct.
* **`openai_token not found` or `API key cannot be empty`**: Confirm your `openai_token` is correctly set in `config.yaml`.
* **`Failed to initialize retriever model`**: Verify that `vector_db_path` and `collection_name` in `config.yaml` are accurate and that the vector database exists at that location (i.e., you've run the ingestion pipeline successfully).
* **Streamlit UI does not load**: Check your console for any Python errors. Ensure all dependencies are installed.
* **No answer or irrelevant answers**: This could indicate an issue with the quality of your ingested data, the `top_k` value, the embedding model, or the LLM's ability to generate appropriate queries/answers. Review the "**Show Queries**" and "**Show Context**" sections in the UI for debugging.

![Screenshot_2025-05-30_at_7.44.29_PM](/uploads/70b018c35f6195dd982df3b81a2df4b2/Screenshot_2025-05-30_at_7.44.29_PM.png)
![Screenshot_2025-05-30_at_7.46.32_PM](/uploads/a7b6d1af693b334d1a94bcdda3593a3d/Screenshot_2025-05-30_at_7.46.32_PM.png)