"""Gradio web interface for the Icebreaker Bot."""

import os
import sys
import logging
import uuid
import gradio as gr

from modules.data_extraction import extract_linkedin_profile
from modules.data_processing import split_profile_data, create_vector_database, verify_embeddings
from modules.llm_interface import change_llm_model
from modules.query_engine import generate_initial_facts, answer_user_query
import config

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(stream=sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Dictionary to store active conversations
active_indices = {}

def process_profile(linkedin_url, api_key, use_mock, selected_model):
    """Process a LinkedIn profile and generate initial facts.
    
    Args:
        linkedin_url: LinkedIn profile URL to process.
        api_key: ProxyCurl API key.
        use_mock: Whether to use mock data.
        selected_model: LLM model to use.
        
    Returns:
        Initial facts about the profile and a session ID for this conversation.
    """
    try:
        # Change LLM model if needed
        if selected_model != config.LLM_MODEL_ID:
            change_llm_model(selected_model)
            
        # Use a generic URL for mock data if none provided
        if use_mock and not linkedin_url:
            linkedin_url = "https://www.linkedin.com/in/jane-doe-mock/"
            
        # Extract profile data
        profile_data = extract_linkedin_profile(
            linkedin_url,
            api_key if not use_mock else None,
            mock=use_mock
        )
        
        if not profile_data:
            return "Failed to retrieve profile data. Please check the URL or API key.", None
        
        # Split data into nodes
        nodes = split_profile_data(profile_data)
        
        if not nodes:
            return "Failed to process profile data into nodes.", None
        
        # Create vector database
        index = create_vector_database(nodes)
        
        if not index:
            return "Failed to create vector database.", None
        
        # Verify embeddings
        if not verify_embeddings(index):
            logger.warning("Some embeddings may be missing or invalid")
        
        # Generate initial facts
        facts = generate_initial_facts(index)
        
        # Generate a unique session ID
        session_id = str(uuid.uuid4())
        
        # Store the index for this session
        active_indices[session_id] = index
        
        # Return the facts and session ID
        return f"Profile processed successfully!\n\nHere are 3 interesting facts about this person:\n\n{facts}", session_id
    
    except Exception as e:
        logger.error(f"Error in process_profile: {e}")
        return f"Error: {str(e)}", None

def chat_with_profile(session_id, user_query, chat_history):
    """Chat with a processed LinkedIn profile.
    
    Args:
        session_id: Session ID for this conversation.
        user_query: User's question.
        chat_history: Chat history (list of message dicts).
        
    Returns:
        Updated chat history and empty string to clear input.
    """
    if not session_id:
        chat_history = chat_history + [
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": "No profile loaded. Please process a LinkedIn profile first."}
        ]
        return chat_history, ""
    
    if session_id not in active_indices:
        chat_history = chat_history + [
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": "Session expired. Please process the LinkedIn profile again."}
        ]
        return chat_history, ""
    
    if not user_query.strip():
        return chat_history, ""
    
    try:
        # Get the index for this session
        index = active_indices[session_id]
        
        # Answer the user's query
        response = answer_user_query(index, user_query)
        
        # Update chat history with message dict format (Gradio 6)
        chat_history = chat_history + [
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": response.response}
        ]
        return chat_history, ""
    
    except Exception as e:
        logger.error(f"Error in chat_with_profile: {e}")
        chat_history = chat_history + [
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": f"Error: {str(e)}"}
        ]
        return chat_history, ""

def create_gradio_interface():
    """Create the Gradio interface for the Icebreaker Bot."""
    # Define available Gemini models
    available_models = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
    ]
    
    with gr.Blocks(theme=gr.themes.Soft(), title="LinkedIn Icebreaker Bot") as demo:
        gr.Markdown(
            """
            # 🧊 LinkedIn Icebreaker Bot
            Generate personalized icebreakers and interesting facts about any LinkedIn profile.
            """
        )
        
        # Use gr.State for session ID
        session_state = gr.State(value=None)
        
        with gr.Tab("Process LinkedIn Profile"):
            with gr.Row():
                with gr.Column():
                    linkedin_url = gr.Textbox(
                        label="LinkedIn URL or Person Name",
                        placeholder="e.g. https://www.linkedin.com/in/username/ or 'Jane Doe'"
                    )
                    use_mock = gr.Checkbox(label="Use Mock Data (for testing)", value=False)
                    api_key = gr.Textbox(
                        label="ProxyCurl API Key (optional fallback)",
                        placeholder="Only needed if Tavily fails",
                        type="password",
                        value=config.PROXYCURL_API_KEY
                    )
                    model_dropdown = gr.Dropdown(
                        choices=available_models,
                        label="Select LLM Model",
                        value=config.LLM_MODEL_ID
                    )
                    process_btn = gr.Button("🔍 Process Profile", variant="primary")
                
                with gr.Column():
                    result_text = gr.Textbox(label="Initial Facts", lines=10)
            
            gr.Markdown(
                "**Powered by AI & Web Search** — enter a LinkedIn URL or just a person's name. "
                "The bot will search the web and extract profile info automatically."
            )
            
            process_btn.click(
                fn=process_profile,
                inputs=[linkedin_url, api_key, use_mock, model_dropdown],
                outputs=[result_text, session_state]
            )
        
        with gr.Tab("Chat"):
            gr.Markdown("Chat with the processed LinkedIn profile")
            
            chatbot = gr.Chatbot(height=500)
            chat_input = gr.Textbox(
                label="Ask a question about the profile",
                placeholder="What is this person's current job title?"
            )
            
            chat_btn = gr.Button("Send")
            
            chat_btn.click(
                fn=chat_with_profile,
                inputs=[session_state, chat_input, chatbot],
                outputs=[chatbot, chat_input]
            )
            
            chat_input.submit(
                fn=chat_with_profile,
                inputs=[session_state, chat_input, chatbot],
                outputs=[chatbot, chat_input]
            )
    
    return demo

if __name__ == "__main__":
    demo = create_gradio_interface()
    # Launch the Gradio interface
    demo.launch(
        server_name="127.0.0.1",  
        server_port=5000,
        share=True
    )