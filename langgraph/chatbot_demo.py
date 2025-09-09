import streamlit as st
import asyncio
import nest_asyncio
from typing import List # For type hinting
from core.config_manager import ConfigManager 
# Import your RAG processing function.
# Ensure 'ai_agents' points to the correct module where question_answer_pipeline is defined.
from ai_agents import question_answer_pipeline
from utils.lib.app_logger import logger as app_logger
from langchain_core.messages import AIMessage # Import AIMessage to access its content

# Import Bedrock Guardrail client and function
from utils.guardrail import check_bedrock_guardrail,bedrockRuntimeClient


config_manager = ConfigManager()
# --- Streamlit Page Configuration ---
# Sets the title and icon for the browser tab.
st.set_page_config(page_title="Intelligent Assist", page_icon="📝")
nest_asyncio.apply()
# --- Bedrock Guardrail Configuration ---
# IMPORTANT: Replace these with your actual Guardrail ID and Version
# You can find these in the Amazon Bedrock console under "Guardrails".
GUARDRAIL_ID = config_manager.get("GUARDRAIL_ID") # e.g., "gr-XXXXXXXXXXXX"
GUARDRAIL_VERSION = config_manager.get("GUARDRAIL_VERSION") # e.g., "1" or "$LATEST"

async def _run_pipeline_async(pipeline_inputs):
                    output= await question_answer_pipeline(pipeline_inputs)
                    return output
# --- Configuration for Authentication ---
# Define your static username and password
USERNAME = "<YOUR USERNAME HERE>"
PASSWORD = "<YOUR PASSWORD HERE>"

# --- Authentication Logic ---
# Initialize session state for authentication if not already present
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# Function to handle the login attempt
def authenticate(username, password):
    if username == USERNAME and password == PASSWORD:
        st.session_state.authenticated = True
        st.success("Logged in successfully!")
        st.rerun() # Rerun the app to show the main content
    else:
        st.error("Invalid Username or Password")

# Display login form if not authenticated
if not st.session_state.authenticated:
    st.title("Login to Intelligent Assist Demo")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit_button = st.form_submit_button("Login")

        if submit_button:
            authenticate(username, password)
else:
    # --- Main Application Content (only shown if authenticated) ---
    st.title("Intelligent Assist Demo")
    st.markdown("Ask a question about Engineering standard.")

# --- Chat History Management ---
# Initialize chat history in Streamlit's session state.
# st.session_state is a dictionary-like object that persists across reruns of the app.
if "messages" not in st.session_state:
    st.session_state.messages = []
    app_logger.info("Initialized new chat session state messages.")


# Display chat messages from history on each app rerun.
# This loop iterates through previously stored messages and renders them.
for message in st.session_state.messages:
    # Use st.chat_message to display messages with an avatar based on the role (user/assistant).
    with st.chat_message(message["role"]):
        st.markdown(message["content"]) # Display the main message content

        # If the message contains 'queries' (from assistant's response), display them in an expander.
        if "queries" in message and message["queries"]:
            with st.expander("Show Queries"):
                for i, query_text in enumerate(message["queries"]):
                    st.markdown(f"**Query {i+1}:** `{query_text}`")
        
        # If the message contains 'context' (retrieved documents from assistant's response), display them.
        if "context" in message and message["context"]:
            with st.expander("Show Context"):
                for i, doc_content in enumerate(message["context"]):
                    st.markdown(f"**Document {i+1}:**")
                    # Using st.info for a visually distinct block for each context document.
                    st.info(doc_content)


# --- User Input and Response Generation ---
# React to user input using st.chat_input.
# The prompt variable will hold the user's input if they type something.
if prompt := st.chat_input("How do I import users?"):
    app_logger.info(f"User input received: '{prompt}'")
    
    # Remove if no need to clear messages (original code had this, keeping it for now)
    st.session_state.messages = []
    # Add user message to the chat history.
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display the user's message immediately in the chat interface.
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display a placeholder for the assistant's response and show a spinner.
    with st.chat_message("assistant"):        
        # If not blocked, proceed with the RAG pipeline
        with st.spinner("Searching for an answer..."): # Re-use spinner for RAG
            # --- Guardrail Check ---
            guardrail_result = check_bedrock_guardrail(
                bedrockRuntimeClient=bedrockRuntimeClient,
                guardrail_id=GUARDRAIL_ID,
                guardrail_version=GUARDRAIL_VERSION,
                input_text=prompt,
                SOURCE='INPUT'
            )

            if guardrail_result['status'] == 'blocked':
                reason = guardrail_result.get('reason', 'The input was blocked by the guardrail.')
                output_text = guardrail_result.get('output_text', 'No specific output message from guardrail.')
                
                app_logger.warning(f"User input blocked by guardrail: {reason}. Output: {output_text}")
                
                st.markdown(f"{output_text}") # Display the guardrail's output message
                
                # Add the guardrail's response to chat history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"{output_text}"
                })
                # Stop further processing for this turn as the input was blocked
                st.stop() 
            elif guardrail_result['status'] == 'error':
                error_msg = f"An error occurred during guardrail check: {guardrail_result.get('message', 'Unknown error')}"
                app_logger.error(error_msg)
                st.error(f"An unexpected error occurred while checking your request. Please try again later. ({error_msg})")
                st.session_state.messages.append({"role": "assistant", "content": f"An error occurred during guardrail check. Please try again."})
                st.stop()
            
            app_logger.info("Input passed guardrail check. Proceeding with RAG pipeline.")

            try:
                # Prepare inputs for the question_answer_pipeline
                inputs = {"messages": [("user", prompt)]}
                # Call the question_answer_pipeline function.

                response_dict = asyncio.run(_run_pipeline_async(inputs))
                print(response_dict)
                # Extract the last message, which should be the AIMessage containing the answer.
                if response_dict and "messages" in response_dict and response_dict["messages"]:
                    last_message = response_dict["messages"][-1]
                    if isinstance(last_message, AIMessage):
                        answer_content: str = last_message.content

                        # --- Guardrail Check for Output ---
                        output_guardrail_result = check_bedrock_guardrail(
                            bedrockRuntimeClient=bedrockRuntimeClient,
                            guardrail_id=GUARDRAIL_ID,
                            guardrail_version=GUARDRAIL_VERSION,
                            input_text=answer_content, # Check the generated answer content
                            SOURCE='OUTPUT' # Specify that this is an output check
                        )

                        if output_guardrail_result['status'] == 'blocked':
                            reason = output_guardrail_result.get('reason', 'The output was blocked by the guardrail.')
                            output_text = output_guardrail_result.get('output_text', 'I cannot provide a response for that query as it was flagged by our safety system.')

                            app_logger.warning(f"Assistant output blocked by guardrail: {reason}. Output: {output_text}")

                            st.markdown(f"{output_text}") # Display the guardrail's output message
                            # Add the guardrail's response to chat history
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": f"{output_text}"
                            })
                            # Stop further processing for this turn as the output was blocked
                            st.stop()
                        elif output_guardrail_result['status'] == 'error':
                            error_msg = f"An error occurred during output guardrail check: {output_guardrail_result.get('message', 'Unknown error')}"
                            app_logger.error(error_msg)
                            st.error(f"An unexpected error occurred while checking the response. Please try again later. ({error_msg})")
                            st.session_state.messages.append({"role": "assistant", "content": f"An error occurred during response check. Please try again."})
                            st.stop()

                        app_logger.info("Output passed guardrail check. Displaying response.")

                        # Extract queries and context from additional_kwargs if available
                        queries: List[str] = last_message.additional_kwargs.get("queries", [])
                        context_content: List[str] = last_message.additional_kwargs.get("context", [])
                        
                        # Display the assistant's answer in the chat.
                        st.markdown(answer_content)
                        app_logger.info("Assistant's answer displayed.")
                        
                        # Optionally display generated queries in an expander.
                        if queries:
                            with st.expander("Show Queries"):
                                for i, query_text in enumerate(queries):
                                    st.markdown(f"**Query {i+1}:** `{query_text}`")
                        
                        # Optionally display retrieved context in an expander.
                        if context_content:
                            with st.expander("Show Context"):
                                for i, doc_text in enumerate(context_content):
                                    st.markdown(f"**Document {i+1}:**")
                                    st.info(doc_text)
                        
                        # Store the assistant's response, queries, and context in session state.
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": answer_content,
                            "queries": queries, # Store generated queries for review
                            "context": context_content # Store retrieved context for review
                        })
                        app_logger.info("Assistant response stored in session state.")
                    else:
                        error_message = "Unexpected response format from question_answer_pipeline: Last message is not an AIMessage."
                        app_logger.error(error_message)
                        st.error(error_message)
                        st.session_state.messages.append({"role": "assistant", "content": "I apologize, but I received an unexpected response from the pipeline."})
                else:
                    error_message = "question_answer_pipeline returned an empty or invalid response."
                    app_logger.error(error_message)
                    st.error(error_message)
                    st.session_state.messages.append({"role": "assistant", "content": "I apologize, but I could not get a valid response from the pipeline."})

            except Exception as e:
                # Handle errors during query processing.
                error_message = f"An error occurred while processing your request: {e}"
                app_logger.error(error_message, exc_info=True) # Log full traceback
                st.error(error_message) # Display error to user
                
                # Add an error message to chat history so it persists.
                st.session_state.messages.append({"role": "assistant", "content": "I apologize, but I encountered an error while processing your request. Please check the logs for more details or try again."})
                app_logger.warning("Error message added to chat history.")