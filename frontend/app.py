"""
Streamlit frontend for pharmacy assistant with token-by-token streaming.
"""
import os
import uuid
import httpx
import streamlit as st
from datetime import datetime


# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


# Page config
st.set_page_config(
    page_title="Pharmacy Assistant",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        margin-bottom: 1rem;
        border-radius: 5px;
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 5px solid #17a2b8;
        padding: 1rem;
        margin-bottom: 1rem;
        border-radius: 5px;
    }
    .stChatMessage {
        border-radius: 10px;
        padding: 1rem;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid.uuid4())
    if "language" not in st.session_state:
        st.session_state.language = "English"


def stream_chat_response(message: str, thread_id: str):
    """
    Stream chat response from backend token by token.
    
    Args:
        message: User message
        thread_id: Thread ID for conversation persistence
        
    Yields:
        Tokens from the response
    """
    try:
        with httpx.stream(
            "POST",
            f"{BACKEND_URL}/chat",
            json={"message": message, "thread_id": thread_id},
            timeout=60.0
        ) as response:
            for line in response.iter_lines():
                if line.startswith("data: "):
                    content = line[6:]  # Remove "data: " prefix
                    
                    if content == "[DONE]":
                        break
                    elif content.startswith("[TOOL_START:"):
                        tool_name = content[12:-1]
                        yield f"\n\n🔧 *Using tool: {tool_name}*\n\n"
                    elif content.startswith("[TOOL_END:"):
                        yield ""
                    else:
                        yield content
                        
    except httpx.RequestError as e:
        yield f"\n\n❌ **Connection Error**: Unable to reach the backend service. Please try again."
    except Exception as e:
        yield f"\n\n❌ **Error**: {str(e)}"


def main():
    """Main Streamlit app."""
    initialize_session()
    
    # Header
    st.markdown('<div class="main-header">💊 Pharmacy Assistant</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">AI-powered assistant for medication information and prescriptions</div>',
        unsafe_allow_html=True
    )
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Language selector
        language = st.selectbox(
            "Language / שפה",
            ["English", "עברית (Hebrew)"],
            index=0 if st.session_state.language == "English" else 1
        )
        st.session_state.language = language
        
        st.divider()
        
        # Information section
        st.header("ℹ️ About")
        st.markdown("""
        This AI assistant can help you with:
        - 📋 Medication information
        - 📦 Inventory checking
        - 🔍 Prescription verification
        """)
        
        st.divider()
        
        # Safety notice
        st.header("⚠️ Important")
        st.markdown("""
        **This assistant provides information only.**
        
        - Does NOT give medical advice
        - Does NOT diagnose conditions
        - Does NOT recommend treatments
        
        Always consult healthcare professionals for medical decisions.
        """)
        
        st.divider()
        
        # Session info
        st.header("🔄 Session")
        st.caption(f"Thread ID: {st.session_state.thread_id[:8]}...")
        
        if st.button("🔄 New Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.thread_id = str(uuid.uuid4())
            st.rerun()
        
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
    
    # Main chat area
    st.markdown('<div class="warning-box">⚠️ <strong>Disclaimer:</strong> This AI assistant provides factual information only and does not replace professional medical advice.</div>', unsafe_allow_html=True)
    
    # Sample questions
    if not st.session_state.messages:
        st.markdown("### 💬 Sample Questions")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📋 Tell me about Ibuprofen", use_container_width=True):
                user_message = "Tell me about Ibuprofen"
                st.session_state.messages.append({"role": "user", "content": user_message})
                st.rerun()
        
        with col2:
            if st.button("📦 Is Metformin in stock?", use_container_width=True):
                user_message = "Is Metformin in stock?"
                st.session_state.messages.append({"role": "user", "content": user_message})
                st.rerun()
        
        with col3:
            if st.button("🔍 Verify my prescription", use_container_width=True):
                user_message = "I want to verify my prescription for Lisinopril. My name is Michael Mizrachi."
                st.session_state.messages.append({"role": "user", "content": user_message})
                st.rerun()
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about medications, check inventory, or verify prescriptions..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Display assistant response with streaming
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Stream the response
            for token in stream_chat_response(prompt, st.session_state.thread_id):
                full_response += token
                message_placeholder.markdown(full_response + "▌")
            
            # Final response without cursor
            message_placeholder.markdown(full_response)
        
        # Add assistant response to history
        st.session_state.messages.append({"role": "assistant", "content": full_response})
    
    # Footer
    st.divider()
    st.caption(f"🕒 Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Powered by OpenAI & LangGraph")


if __name__ == "__main__":
    main()
