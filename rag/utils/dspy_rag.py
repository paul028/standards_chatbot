import dspy
from typing import List, Dict, Any, Tuple # For type hinting

# Import custom modules
from rag.utils.vector_index import initialize_retriever_model
from core.config_manager import ConfigManager
from utils.lib.app_logger import logger as app_logger


# --- Configuration Loading ---
# Load configuration settings from the central config.yaml file
config_manager = ConfigManager()

# Retrieve API key for OpenAI
openai_api_key = config_manager.get("openai_token")
if not openai_api_key:
    app_logger.critical("OpenAI API token not found in config.yaml. Please set 'openai_token'.")
    # In a production app, you might raise an error or exit here.
    # For now, we'll proceed, but LLM initialization might fail.

# Retrieve vector database path and collection name
vector_db_path = config_manager.get("vector_db_path")
collection_name = config_manager.get("collection_name")
if not vector_db_path or not collection_name:
    app_logger.critical("Vector database path or collection name not found in config.yaml.")

# Retrieve the number of top relevant documents to fetch
top_k = config_manager.get("top_k")
if top_k is None:
    app_logger.warning("top_k not found in config.yaml. Defaulting to 3.")
    top_k = 3 # Set a default if not found in config


# --- LLM Initialization Function ---
def initialize_llm(
    model_name: str = "openai/gpt-4o-mini",
    api_key: str = openai_api_key, # Uses the loaded API key by default
    max_tokens: int = 4096,
):
    """
    Initializes and returns a DSPy Language Model (LM) instance.

    This function sets up the connection to the specified OpenAI-compatible
    large language model using the provided API key and token limit.

    Args:
        model_name (str): The identifier for the language model to use.
                          Defaults to "openai/gpt-4o-mini".
        api_key (str): The API key for authenticating with the language model service.
                       Defaults to the 'openai_token' loaded from config.yaml.
        max_tokens (int): The maximum number of tokens allowed in the model's response.
                          Defaults to 4096.

    Returns:
        dspy.dsp.LM: An initialized DSPy Language Model instance.

    Raises:
        ValueError: If the API key is missing, preventing LLM initialization.
    """
    if not api_key:
        app_logger.error("API key is required to initialize the Language Model.")
        raise ValueError("API key cannot be empty for LLM initialization.")

    app_logger.info(f"Initializing LLM: {model_name} with max_tokens={max_tokens}")
    llm = dspy.LM(model=model_name, api_key=api_key, max_tokens=max_tokens)
    return llm


# --- RAG Pipeline Configuration Function ---
def rag_pipeline(
    llm = None, # Allow LLM to be passed or initialized internally
    retriever_model= None # Allow Retriever to be passed or initialized internally
) -> 'RAG': # Using string literal for forward reference to RAG class
    """
    Configures and initializes the main RAG (Retrieval-Augmented Generation) pipeline.

    This function sets up the DSPy environment by configuring the Language Model (LM)
    and Retrieval Model (RM) that the RAG module will use. It then instantiates
    the RAG class, which defines the multi-hop retrieval and answer generation logic.

    Args:
        llm (dspy.dsp.LM, optional): An already initialized DSPy Language Model.
                                    If None, `initialize_llm()` will be called.
        retriever_model (dspy.dsp.Retrieve, optional): An already initialized DSPy Retrieval Model.
                                                      If None, `initialize_retriever_model()` will be called
                                                      using global config values.

    Returns:
        RAG: An initialized instance of the RAG pipeline module.
    """
    app_logger.info("Configuring DSPy with LLM and Retriever Model.")

    # Initialize LLM if not provided
    if llm is None:
        app_logger.info("LLM not provided, initializing default LLM.")
        llm = initialize_llm() # Calls the function defined above

    # Initialize Retriever Model if not provided
    if retriever_model is None:
        app_logger.info(f"Retriever Model not provided, initializing with collection='{collection_name}', path='{vector_db_path}', k={top_k}.")
        retriever_model = initialize_retriever_model(
            vector_db_name=collection_name,
            path=vector_db_path,
            k=top_k
        )
        if not retriever_model:
            app_logger.error("Failed to initialize retriever model. Ensure vector_db_path and collection_name are correct.")
            raise RuntimeError("Retriever model initialization failed.")


    # Configure DSPy globally with the LM and RM
    # This makes the configured models available to all DSPy Modules and Programs.
    dspy.configure(lm=llm, rm=retriever_model)
    app_logger.info("DSPy configured successfully.")

    # Instantiate the RAG pipeline module
    rag_instance = RAG()
    app_logger.info("RAG pipeline module instantiated.")
    return rag_instance


# --- DSPy Signatures ---
# Signatures define the inputs and outputs for specific tasks within DSPy.

class GenerateQuery(dspy.Signature):
    """
    Generate an optimized search query from a given question and optional context.

    This signature helps the LLM understand that its task is to transform
    a user's natural language question into a concise query string
    that is suitable for a retrieval model to search a vector database.

    Input Fields:
        context (dspy.InputField): Optional relevant facts or retrieved information
                                   that can help refine the query.
        question (dspy.InputField): The user's original question.

    Output Fields:
        query (dspy.OutputField): The generated search query string.
    """
    context = dspy.InputField(desc="may contain relevant facts")
    question = dspy.InputField()
    query = dspy.OutputField()


class Answer(dspy.Signature):
    """
    Generate a helpful answer to a user's question based on provided context.

    This signature guides the LLM to act as an intelligent assistant,
    synthesizing information from Zendesk articles (provided as context)
    to answer the user's query. It also instructs the LLM to include
    reference article titles and hyperlinks when available in the context.

    Input Fields:
        context (dspy.InputField): Relevant facts derived from Zendesk articles.
        question (dspy.InputField): The user's original question.

    Output Fields:
        answer (dspy.OutputField): The generated answer, including references if possible.
    """
    context = dspy.InputField(desc="may contain relevant facts")
    question = dspy.InputField()
    answer = dspy.OutputField()


# --- RAG Module Definition ---
# This class defines the multi-hop RAG pipeline using DSPy Modules.

class RAG(dspy.Module):
    """
    A multi-hop Retrieval-Augmented Generation (RAG) pipeline using DSPy.

    This module orchestrates the process of generating search queries,
    retrieving relevant passages, refining context, and finally generating
    a comprehensive answer based on the accumulated information. It supports
    multiple 'hops' to iteratively refine the retrieval process.
    """
    def __init__(self, passages_pe_hop: int = 3, max_hop: int = 3):
        """
        Initializes the RAG module with its constituent DSPy components.

        Args:
            passages_pe_hop (int): The number of top relevant passages to retrieve
                                   in each retrieval hop. Defaults to 3.
            max_hop (int): The maximum number of retrieval-generation iterations (hops)
                           to perform. Defaults to 3.
        """
        super().__init__()
        app_logger.info(f"Initializing RAG module with passages_pe_hop={passages_pe_hop}, max_hop={max_hop}.")

        # Define the query generation sub-modules for each hop.
        # ChainOfThought encourages step-by-step reasoning for query generation.
        self.generate_query = [
            dspy.ChainOfThought(GenerateQuery) for _ in range(max_hop)
        ]
        app_logger.debug(f"Initialized {max_hop} GenerateQuery ChainOfThought modules.")

        # Define the retrieval sub-module.
        # It uses the globally configured Retrieval Model (RM).
        self.retrieve = dspy.Retrieve(k=passages_pe_hop)
        app_logger.debug(f"Initialized Retrieve module with k={passages_pe_hop}.")

        # Define the answer generation sub-module.
        # ChainOfThought encourages step-by-step reasoning for answer generation.
        self.generate_answer = dspy.ChainOfThought(Answer)
        app_logger.debug("Initialized GenerateAnswer ChainOfThought module.")

        self.max_hop = max_hop # Store max_hop for use in the forward pass

    def forward(self, question: str) -> Tuple[dspy.Prediction, List[str]]:
        """
        Executes the multi-hop RAG pipeline for a given question.

        The pipeline works as follows:
        1. Initializes an empty context.
        2. Iterates for `max_hop` times:
           a. Generates a search query based on the current context and question.
           b. Retrieves relevant passages using the generated query.
           c. Accumulates new passages into the context (ensuring uniqueness).
        3. Generates the final answer using the accumulated context and original question.

        Args:
            question (str): The user's query or question.

        Returns:
            Tuple[dspy.Prediction, List[str]]:
                - dspy.Prediction: An object containing the final answer and the
                                   accumulated context (accessible via .answer and .context).
                - List[str]: A list of all queries generated during the multi-hop process.
        """
        app_logger.info(f"Starting RAG forward pass for question: '{question}'")
        context = [] # Initialize an empty list to accumulate retrieved contexts
        queries = [] # Initialize a list to store all generated queries

        # Loop for a maximum number of hops to refine retrieval
        for hop in range(self.max_hop):
            app_logger.debug(f"Executing RAG hop {hop + 1}/{self.max_hop}")
            
            # Use the query generation module for the current hop
            # It generates a query based on accumulated context and the original question.
            query_response = self.generate_query[hop](
                context=context, # Pass current accumulated context to help refine the query
                question=question
            )
            query = query_response.query
            queries.append(query) # Store the generated query
            app_logger.info(f"Hop {hop + 1} generated query: '{query}'")

            # Retrieve relevant passages using the generated query
            # The 'retrieve' module uses the globally configured Retrieval Model (RM).
            passages = self.retrieve(query).passages
            app_logger.info(f"Hop {hop + 1} retrieved {len(passages)} passages.")
            app_logger.debug(f"Retrieved passages: {passages}")

            # Accumulate unique passages into the context for the next hop or final answer generation
            context = list(set(context + passages))
            app_logger.debug(f"Accumulated context size after hop {hop + 1}: {len(context)} passages.")

        # Generate the final answer using the full accumulated context
        # The 'generate_answer' module uses the globally configured Language Model (LM).
        app_logger.info("Generating final answer using accumulated context.")
        prediction = self.generate_answer(context=context, question=question)
        
        app_logger.info("RAG forward pass completed.")
        # Return the final prediction (answer and context) and the list of generated queries
        return dspy.Prediction(context=context, answer=prediction.answer), queries

