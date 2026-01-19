import streamlit as st

st.set_page_config(
    page_title="AI Tutor LMS",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI Tutor Learning Management System")

st.markdown("""
### Welcome to the AI Tutor LMS Demo

This is a demonstration of an AI-powered Learning Management System.

**Features:**
- **📂 Courses**: Upload and manage PDF/Text course materials.
- **🤖 AI Tutor**: Chat with an AI that answers questions based *strictly* on your course content.

👈 **Navigate using the sidebar to get started.**
""")

# Initialize session state for chat history if not present
if "messages" not in st.session_state:
    st.session_state.messages = []
