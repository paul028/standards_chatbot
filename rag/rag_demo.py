import streamlit as st

from typing import List, Dict, Any # For type hinting

# Import your RAG processing function.
# Ensure 'utils.rag_helper' points to the correct module where process_query is defined.
from utils.rag_helper import process_query
from utils.lib.app_logger import logger as app_logger

# --- Streamlit Page Configuration ---
# Sets the title and icon for the browser tab.
st.set_page_config(page_title="Zendesk RAG", page_icon="📝")

# Displays the main title of the application on the Streamlit page.
st.title("📝 Simple Zendesk RAG Demo")

# Provides a brief introduction or instruction to the user.
st.markdown("Ask a question about Engineering standard features, and I'll try to find an answer from the Zendesk articles!")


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
    
    # Add user message to the chat history.
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display the user's message immediately in the chat interface.
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display a placeholder for the assistant's response and show a spinner.
    with st.chat_message("assistant"):
        with st.spinner("Searching for an answer..."):
            try:
                # Call the backend processing function (your RAG pipeline).
                # This function is expected to return the prediction object (answer + context)
                # and the list of generated queries.
                prediction, queries = process_query(prompt)
                
                # Extract the answer and context from the prediction object.
                answer_content: str = prediction.answer
                context_content: List[str] = prediction.context 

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
                # This ensures they are displayed on subsequent reruns.
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": answer_content,
                    "queries": queries, # Store generated queries for review
                    "context": context_content # Store retrieved context for review
                })
                app_logger.info("Assistant response stored in session state.")

            except Exception as e:
                # Handle errors during query processing.
                error_message = f"An error occurred while processing your request: {e}"
                app_logger.error(error_message, exc_info=True) # Log full traceback
                st.error(error_message) # Display error to user
                
                # Add an error message to chat history so it persists.
                st.session_state.messages.append({"role": "assistant", "content": "I apologize, but I encountered an error while processing your request. Please check the logs for more details or try again."})
                app_logger.warning("Error message added to chat history.")