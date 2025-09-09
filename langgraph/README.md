Here's the updated `README.md` for your LangGraph Zendesk RAG Demo, incorporating all the details you've provided:

-----

# LangGraph Zendesk RAG Demo

This application showcases a straightforward Retrieval-Augmented Generation (RAG) system built with Streamlit and LangGraph. Its primary function is to answer questions using a knowledge base compiled from Engineering standard Zendesk articles.

## Features

  * **Interactive Chat Interface:** A user-friendly Streamlit interface where you can ask questions and receive AI-generated answers.
  * **Context and Query Transparency:** The application provides insight into its reasoning by displaying the search queries it generated and the relevant document chunks (context) retrieved from the vector database.
  * **Robust Error Handling and Logging:** Includes basic error management for pipeline issues, and detailed activities are logged via `app_logger`.

## How to Get Started

To run this application, please follow these steps carefully:

### 1\. Prerequisites

  * **Python 3.8+:** Make sure you have a compatible Python version installed on your system.
  * **Vector Database Resources:** You'll need to extract the `langgraph_vectordb` zip file.
      * **Source:** Download from `s3://intelligent-assist-knowledge-base/langgraph_vectordb/`
      * **Destination:** Extract this zip file into your local `intelligent_assist` directory. Once extracted, it should create a folder named `vector_db_resources` within `intelligent_assist`. This directory will contain the Chromadb resources, which are derived from chunked Zendesk articles.

### 2\. Install Dependencies

Navigate to the `src/scripts/langgraph/` directory in your terminal and install all the necessary Python packages using the provided `requirements.txt` file:

```bash
pip install -r requirements.txt
```

### 3\. Configure the Application (`config.yaml`)

Before running the app, you need to set up your configurations. Create a file named `config.yaml` in your project's root or an accessible location (ensure your application knows where to find it). Use the template below and **fill in your actual values**, especially your API keys.


### 4\. Run the Streamlit Application

After installing the dependencies and ensuring your `vector_db_resources` are in place and your `config.yaml` is configured, navigate to the `src/scripts/` directory in your terminal and execute the following command:

```bash
streamlit run langgraph/chatbot_demo.py
```

This command will automatically open the application in your default web browser.

## Application Usage

Once the application is running:

1.  **Ask a Question:** Simply type your question about Engineering standard features into the chat input box at the bottom of the page.
2.  **View the Answer:** The application will process your query and display the relevant answer, synthesized from the Zendesk articles.
3.  **Inspect Details (Optional):**
      * Click on **"Show Queries"** to see the exact search queries the AI generated to retrieve information.
      * Click on **"Show Context"** to review the specific document chunks (from Zendesk articles) that were used to formulate the answer.

## Project Structure

  * `src/scripts/langgraph/langgraph_demo.py`: This is the main Streamlit application file.
  * `src/scripts/langgraph/requirements.txt`: Lists all the necessary Python dependencies for the project.
  * `ai_agents.py`: (Assumed location) This file is expected to contain the `Youtube_pipeline` function, which orchestrates the RAG logic.
  * `utils/lib/app_logger.py`: (Assumed location) This file likely contains the logging configuration for the entire application.

**Note:** The `Youtube_pipeline` and `app_logger` modules are imported from outside the immediate `langgraph` directory. This implies they reside in `ai_agents.py` and `utils/lib/app_logger.py` relative to your project's root or Python's `PYTHONPATH`. Please ensure these files are correctly set up and accessible for the application to run without issues.

## Why We Use `HumanMessage` and `SystemMessage`

In this project, we utilize `HumanMessage` and `SystemMessage` from `langchain_core.messages` to structure our AI agent's conversations. This approach offers several key benefits:

  * **Clearer Communication:** It explicitly tells the AI whether a message is from a user (`HumanMessage`) or an instruction from the system (`SystemMessage`). This helps the AI understand context better and interpret prompts according to their source.
  * **Improved AI Behavior:** By distinguishing roles, the AI can process information more accurately and respond appropriately. This is crucial for adhering to system guidelines (e.g., "only use provided sources," "do not hallucinate") and for guiding the AI's generation process.
  * **Easier Agent Development:** It makes it simpler to build and manage complex AI workflows, especially when multiple agents or sequential steps are involved in a LangGraph application, by clearly defining who is saying what and what role each message plays in the conversational flow.