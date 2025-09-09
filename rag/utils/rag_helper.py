import logging
from typing import Tuple, List

from utils.dspy_rag import rag_pipeline, RAG
from utils.lib.app_logger import logger as app_logger


def process_query(query: str):
    """
    Processes a user's query through the configured DSPy RAG pipeline.

    This function serves as an entry point for interacting with the RAG system.
    It initializes the RAG pipeline (which sets up the LLM and retriever),
    then passes the user's question to it to get an answer and the generated
    search queries.

    Args:
        query (str): The user's input question or query string.

    Returns:
        Tuple[dspy.Prediction, List[str]]:
            - A `dspy.Prediction` object: Contains the final answer (`.answer`)
              and the relevant context passages (`.context`) used to form the answer.
            - A list of strings: Contains all the intermediate search queries
              generated during the multi-hop retrieval process.

    Raises:
        Exception: Catches and logs any exceptions that occur during the
                   RAG pipeline execution.
    """
    app_logger.info(f"Received query for processing: '{query}'")
    
    try:
        # Initialize the RAG pipeline. This will load configurations,
        # set up the LLM, and the retriever model for DSPy.
        # It's important that `rag_pipeline()` is designed to be idempotent
        # or handle re-initialization gracefully if called multiple times.
        rag_instance: RAG = rag_pipeline()
        app_logger.info("DSPy RAG pipeline initialized for query processing.")

        # Execute the RAG pipeline with the user's question.
        # The pipeline will generate queries, retrieve passages, and formulate an answer.
        prediction, queries = rag_instance(question=query)
        
        app_logger.info("Query processing completed successfully.")
        app_logger.debug(f"Generated queries: {queries}")
        app_logger.debug(f"Prediction answer (first 100 chars): {prediction.answer[:100]}...")
        
        return prediction, queries
    
    except Exception as e:
        app_logger.error(f"An error occurred while processing the query '{query}': {e}", exc_info=True)
        # Re-raise the exception after logging, or handle it based on your application's error strategy.
        raise
