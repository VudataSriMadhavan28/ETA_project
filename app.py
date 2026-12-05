import streamlit as st
from dotenv import load_dotenv
from agents.manager_agent import transform_content
from database.db import init_db, save_transformation, get_history
from utils.file_reader import extract_text
from utils.export import make_docx

load_dotenv()
init_db()

st.set_page_config(page_title="GenAI Studio", page_icon="✨", layout="wide")

st.markdown("""
<style>
.stApp {background:#0b1020;color:#eef2ff}
.block-container {max-width:1200px;padding-top:2rem}
.hero {padding:30px 34px;border-radius:20px;background:linear-gradient(120deg,#172554,#312e81,#581c87);margin-bottom:22px}
.hero h1 {color:white;font-size:2.25rem;margin:0}
.hero p {color:#dbeafe;margin:8px 0 0}
.panel {background:#151e33;border:1px solid #293653;padding:18px;border-radius:14px}
.small-muted {color:#a5b4fc;font-size:.9rem}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("✨ GenAI Studio")
    st.caption("Content transformation workspace")
    page = st.radio("Workspace", ["Create", "History", "About"])
    st.divider()
    st.caption("Powered by Google Gemini")

if page == "Create":
    st.markdown("""<div class="hero"><h1>Transform content into insight.</h1>
    <p>Upload a document or paste text. Generate summaries, quizzes, reports, notes and more.</p></div>""", unsafe_allow_html=True)

    c1,c2,c3 = st.columns(3)
    c1.metric("Transformation tools", "6")
    c2.metric("Input formats", "PDF · TXT")
    c3.metric("AI workflow", "Gemini")

    left, right = st.columns([1,1], gap="large")
    with left:
        st.subheader("1. Add your source")
        uploaded = st.file_uploader("Upload a PDF or TXT file", type=["pdf","txt"])
        pasted = st.text_area("Or paste your content", height=260, placeholder="Paste an article, lecture notes, report or any text...")
        source = ""
        source_name = "Pasted text"
        if uploaded is not None:
            try:
                source = extract_text(uploaded)
                source_name = uploaded.name
                st.success(f"Loaded {uploaded.name}")
            except Exception as exc:
                st.error(f"Could not read file: {exc}")
        elif pasted.strip():
            source = pasted.strip()

    with right:
        st.subheader("2. Choose a transformation")
        task = st.selectbox("Output type", [
            "Summary", "Quiz (MCQs)", "Study questions", "Structured report",
            "Study notes", "Simplify the content", "Ask a question"
        ])
        if task == "Ask a question":
            question = st.text_input("Your question", placeholder="What are the main findings?")
        else:
            question = ""
        length = st.select_slider("Output detail", options=["Brief","Balanced","Detailed"], value="Balanced")
        audience = st.selectbox("Writing style", ["Clear and simple","Student-friendly","Professional","Technical"])
        generate = st.button("✨ Generate content", type="primary", use_container_width=True)

    if generate:
        if not source.strip():
            st.warning("Please upload a document or paste some content first.")
        elif len(source) < 30:
            st.warning("Please provide a little more source content (at least 30 characters).")
        else:
            with st.spinner("Reading your content and generating the result..."):
                try:
                    result = transform_content(source, task, length, audience, question)
                    st.session_state["latest_result"] = result
                    st.session_state["latest_task"] = task
                    st.session_state["latest_source"] = source_name
                    save_transformation(source_name, task, result)
                except Exception as exc:
                    st.error(f"Generation failed: {exc}")
                    st.info("Check your Gemini API key, model name, internet connection and API quota.")

    if st.session_state.get("latest_result"):
        st.divider()
        st.subheader("3. Your generated result")
        st.caption(f"{st.session_state.get('latest_task')} · Source: {st.session_state.get('latest_source')}")
        st.markdown(st.session_state["latest_result"])
        result = st.session_state["latest_result"]
        d1,d2 = st.columns(2)
        d1.download_button("⬇ Download TXT", result, file_name="genai_output.txt", mime="text/plain", use_container_width=True)
        docx_bytes = make_docx(st.session_state.get("latest_task","Generated Content"), result)
        d2.download_button("⬇ Download DOCX", docx_bytes, file_name="genai_output.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)

elif page == "History":
    st.markdown('<div class="hero"><h1>Transformation history</h1><p>Review previous outputs generated in this workspace.</p></div>', unsafe_allow_html=True)
    history = get_history()
    if not history:
        st.info("No transformations saved yet. Generate your first result in Create.")
    else:
        for item in history:
            with st.expander(f"{item['created_at']} · {item['task']} · {item['source_name']}"):
                st.markdown(item["result"])

else:
    st.markdown('<div class="hero"><h1>About GenAI Studio</h1><p>A generative AI platform for transforming source content into useful learning and work formats.</p></div>', unsafe_allow_html=True)
    st.subheader("What it can do")
    st.markdown("""
    - **Summaries:** condense long content into key ideas.
    - **Quizzes:** create multiple-choice practice questions with answers.
    - **Study questions:** generate short- and long-answer questions.
    - **Reports:** organize source information into a structured report.
    - **Study notes:** produce headings, definitions and bullet points.
    - **Simplification:** explain difficult material in accessible language.
    - **Ask a question:** answer using the supplied source as context.

    The app uses a manager workflow to route each request to a specialized prompt agent,
    then applies shared instructions for grounded, readable output. Always review AI output
    before relying on it.
    """)
    st.caption("Built with Python · Streamlit · Google Gemini · SQLite")
