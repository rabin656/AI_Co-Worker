import streamlit as st
import os

st.set_page_config(page_title="Courses", page_icon="📚", layout="wide")

st.title("📚 Course Management")

# Directory to save uploaded files
UPLOAD_DIR = "files"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

st.markdown("### Upload Course Materials")
uploaded_file = st.file_uploader("Upload PDF or Text file", type=["pdf", "txt"])

if uploaded_file is not None:
    # Save the file
    file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.success(f"Uploaded: {uploaded_file.name}")
    
    with st.spinner("Processing document and updating AI knowledge base..."):
        try:
            from utils import load_document, update_vectorstore
            docs = load_document(file_path)
            update_vectorstore(docs)
            st.success("✅ Content processed and added to AI Tutor!")
        except Exception as e:
            st.error(f"Error processing file: {e}")

st.divider()

st.markdown("### Available Course Materials")
files = os.listdir(UPLOAD_DIR)
if files:
    for file in files:
        with st.expander(f"📄 {file}"):
            st.write(f"Filename: {file}")
            # Placeholder for file preview or delete
            st.caption("Content preview not yet implemented.")
else:
    st.info("No materials uploaded yet.")
