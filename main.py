import streamlit as st
from google import genai
from google.genai import types
import tempfile
import os

# ---------------- CONFIG & SECRETS ---------------- #

# When running locally, create a .streamlit/secrets.toml file with:
# GEMINI_API_KEY = "your_key_here"
# When deploying, add this to the Streamlit Cloud Secrets dashboard.
GEMINI_API_KEY = "AIzaSyA4uIuxtXhxJw4XtBroffVP_DkB1S7elTQ"
# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="ExamIQ",
    page_icon="📘",
    layout="centered"
)

# ---------------- CUSTOM CSS ---------------- #

st.markdown("""
<style>
html, body, [class*="css"]  { background-color: #0b0b0f; color: white; font-family: 'Inter', sans-serif; }
.block-container { padding-top: 2rem; max-width: 850px; }
h1 { font-size: 3rem; font-weight: 700; text-align: center; color: white; }
.subtext { text-align: center; color: #9ca3af; margin-bottom: 2rem; font-size: 1rem; }
.upload-box { border: 1px solid #2a2a35; border-radius: 18px; padding: 20px; background: #111116; }
.stButton button { background: linear-gradient(90deg, #7c3aed, #2563eb); color: white; border: none; border-radius: 12px; padding: 12px 24px; font-weight: 600; width: 100%; }
.result-box { background: #111116; border: 1px solid #2a2a35; border-radius: 18px; padding: 22px; margin-top: 20px; }
.section-title { font-size: 1.3rem; font-weight: 700; margin-bottom: 10px; color: white; }
hr { border-color: #2a2a35; }

/* Styling for the text input to look like the rest of the theme */
.stTextInput input {
    background-color: #111116 !important;
    color: white !important;
    border: 1px solid #2a2a35 !important;
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TITLE ---------------- #

st.markdown("<h1>ExamIQ</h1>", unsafe_allow_html=True)
st.markdown("<div class='subtext'>Upload Notes & PYQs to generate summaries, MCQs, viva questions and smart revision notes.</div>", unsafe_allow_html=True)

# ---------------- GEMINI SDK 3.0 SETUP ---------------- #

client = genai.Client(api_key="AIzaSyA4uIuxtXhxJw4XtBroffVP_DkB1S7elTQ")
MODEL_ID = "gemini-3.1-flash-lite"

# ---------------- FILE READING UTILITY ---------------- #

def upload_to_ai_studio(file):
    try:
        suffix = f".{file.name.split('.')[-1]}"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file.getvalue())
            tmp_path = tmp.name
        
        g_file = client.files.upload(file=tmp_path)
        os.unlink(tmp_path)
        return g_file
    except Exception as e:
        st.error(f"Error uploading {file.name}: {e}")
        return None

# ---------------- UPLOAD SECTION ---------------- #

st.markdown("<div class='upload-box'>", unsafe_allow_html=True)

uploaded_files = st.file_uploader(
    "Upload Study Material (PDF, DOCX, PPTX, TXT)",
    type=["pdf", "docx", "pptx", "txt"],
    accept_multiple_files=True
)

# Changed to text_input so 'Enter' works better
user_prompt = st.text_input(
    "",
    placeholder="Ask a question and press Enter..."
)

generate = st.button("Generate Exam Intelligence")

st.markdown("</div>", unsafe_allow_html=True)

# ---------------- PROCESS & GENERATE ---------------- #

# Trigger logic if button is clicked OR if Enter is pressed in text_input
if generate or (user_prompt and not uploaded_files == []):
    if not uploaded_files and not user_prompt:
        st.warning("Please upload files or enter a prompt.")
    else:
        ai_files = []
        if uploaded_files:
            with st.spinner("Uploading documents (250MB limit)..."):
                for f in uploaded_files:
                    processed_file = upload_to_ai_studio(f)
                    if processed_file:
                        ai_files.append(processed_file)

        with st.spinner("Gemini 3.1 is analyzing..."):
            try:
                instructions = f"""
                You are a professional educational AI assistant.
                Analyze the provided content and generate:
                1. A comprehensive Summary.
                2. A list of Important Topics.
                3. Predicted Exam Questions.
                4. Practice MCQs and Viva Questions.
                5. Smart Quick Revision Notes.

                USER SPECIFIC REQUEST: {user_prompt}
                """
                
                content_payload = ai_files + [instructions]

                response = client.models.generate_content(
                    model=MODEL_ID,
                    contents=content_payload
                )

                st.markdown(f"""
                    <div class='result-box'>
                        <div class='section-title'>Generated Output</div>
                        <hr>
                        <div style='line-height:1.8; color:#d1d5db; white-space: pre-wrap;'>
                        {response.text}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Analysis failed: {e}")