
import streamlit as st
import sqlite3
import os
import io
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from docx import Document

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="GenAI Content Platform",
    page_icon="🤖",
    layout="wide"
)

load_dotenv()

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect("history.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transformation TEXT,
            result TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_history(transformation, result):
    conn = sqlite3.connect("history.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO history (transformation, result, created_at)
        VALUES (?, ?, ?)
    """, (
        transformation,
        result,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect("history.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, transformation, created_at
        FROM history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


def get_history_result(record_id):
    conn = sqlite3.connect("history.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT result FROM history WHERE id = ?",
        (record_id,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else None


init_db()

# ---------------- API CONFIG ----------------

API_KEY = os.getenv("GEMINI_API_KEY", "")

try:
    if not API_KEY:
        API_KEY = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    pass

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background: #0b1020;
    color: #eef2ff;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    padding: 35px;
    border-radius: 20px;
    background: linear-gradient(
        120deg,
        #172554,
        #312e81,
        #581c87
    );
    margin-bottom: 25px;
}

.hero h1 {
    color: white;
    font-size: 2.3rem;
    margin: 0;
}

.hero p {
    color: #dbeafe;
    font-size: 1.05rem;
    margin-top: 10px;
}

.panel {
    background: #151e33;
    border: 1px solid #293653;
    padding: 20px;
    border-radius: 14px;
}

.small-muted {
    color: #a5b4fc;
    font-size: 0.9rem;
}

div[data-testid="stMetric"] {
    background: #151e33;
    border: 1px solid #293653;
    padding: 15px;
    border-radius: 12px;
}

.stButton button {
    background: linear-gradient(
        90deg,
        #4f46e5,
        #9333ea
    );
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: bold;
    width: 100%;
    min-height: 42px;
}

.stButton button:hover {
    border: 1px solid #a5b4fc;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HERO SECTION ----------------

st.markdown("""
<div class="hero">
    <h1>🤖 GenAI Content Transformation Platform</h1>
    <p>
        Transform documents and text into intelligent insights.
        Generate summaries, quizzes, reports, notes and more
        using Google Gemini AI.
    </p>
</div>
""", unsafe_allow_html=True)

# ---------------- DASHBOARD METRICS ----------------

history = get_history()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Transformation Tools", "6")

with col2:
    st.metric("Input Formats", "PDF / TXT / Text")

with col3:
    st.metric("AI Workflow", "Gemini")

st.divider()

# ---------------- SIDEBAR ----------------

st.sidebar.title("⚙️ Navigation")

page = st.sidebar.radio(
    "Choose Page",
    [
        "🏠 Home",
        "📚 History",
        "ℹ️ About"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Powered by Google Gemini AI")

# ---------------- TEXT EXTRACTION ----------------

def extract_text(uploaded_file):

    if uploaded_file is None:
        return ""

    file_type = uploaded_file.name.lower()

    if file_type.endswith(".txt"):
        content = uploaded_file.getvalue()

        return content.decode(
            "utf-8",
            errors="ignore"
        )

    elif file_type.endswith(".pdf"):

        pdf = PdfReader(uploaded_file)

        pages = []

        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                pages.append(page_text)

        return "\n".join(pages)

    return ""


# ---------------- TRANSFORMATION PROMPTS ----------------

def get_prompt(transformation, source):

    prompts = {

        "AI Summary": f"""
        Create a clear and meaningful summary of the
        following content.

        Include:
        - Main idea
        - Important concepts
        - Key information
        - Conclusion

        Keep the summary easy to understand.

        SOURCE CONTENT:
        {source}
        """,

        "Quiz Generator": f"""
        Create a quiz based on the following content.

        Requirements:
        - Generate 10 multiple-choice questions.
        - Give 4 options for each question.
        - Clearly identify the correct answer.
        - Provide a short explanation for each answer.

        SOURCE CONTENT:
        {source}
        """,

        "Report Generator": f"""
        Create a professional report based on
        the following content.

        Include:
        1. Title
        2. Introduction
        3. Objectives
        4. Main Findings
        5. Analysis
        6. Conclusion
        7. Recommendations

        SOURCE CONTENT:
        {source}
        """,

        "Study Notes Generator": f"""
        Convert the following content into
        organized study notes.

        Include:
        - Main headings
        - Subheadings
        - Definitions
        - Important concepts
        - Examples where relevant
        - Exam preparation points

        Use simple student-friendly language.

        SOURCE CONTENT:
        {source}
        """,

        "Key Points Extractor": f"""
        Extract the most important points
        from the following content.

        Requirements:
        - List the important points.
        - Use clear bullet points.
        - Avoid unnecessary information.
        - Preserve important facts and figures.

        SOURCE CONTENT:
        {source}
        """,

        "Question & Answers Generator": f"""
        Generate 10 useful questions and answers
        based on the following content.

        Requirements:
        - Include clear questions.
        - Give accurate answers.
        - Cover all important topics.
        - Use simple language.

        SOURCE CONTENT:
        {source}
        """
    }

    return prompts[transformation]


# ---------------- GEMINI AI ----------------

def generate_content(transformation, source):

    if not API_KEY:
        raise ValueError(
            "Gemini API key is missing. Add GEMINI_API_KEY to your .env file."
        )

    client = genai.Client(api_key=API_KEY)

    prompt = get_prompt(transformation, source)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text


# ---------------- DOWNLOAD FUNCTIONS ----------------

def create_docx(content, transformation):

    document = Document()

    document.add_heading(
        transformation,
        level=1
    )

    document.add_paragraph(
        "Generated by GenAI Content Transformation Platform"
    )

    document.add_paragraph(
        datetime.now().strftime("%d-%m-%Y %H:%M")
    )

    for line in content.split("\n"):
        document.add_paragraph(line)

    output = io.BytesIO()

    document.save(output)

    output.seek(0)

    return output


# ---------------- HOME PAGE ----------------

if page == "🏠 Home":

    st.markdown("## 1. Add Your Source")

    st.markdown(
        '<p class="small-muted">Upload a PDF or TXT file, '
        'or paste your content below.</p>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Upload your document",
        type=["pdf", "txt"],
        help="Maximum file size: 200 MB"
    )

    pasted_text = st.text_area(
        "Or paste your text here",
        height=180,
        placeholder="Paste your document content here..."
    )

    st.markdown("---")

    st.markdown("## 2. Choose a Transformation")

    transformations = [
        "AI Summary",
        "Quiz Generator",
        "Report Generator",
        "Study Notes Generator",
        "Key Points Extractor",
        "Question & Answers Generator"
    ]

    transformation = st.selectbox(
        "Select your AI transformation",
        transformations
    )

    st.markdown("---")

    st.markdown("## 3. Generate AI Content")

    if st.button(
        "✨ Generate with Gemini AI",
        use_container_width=True
    ):

        source = pasted_text.strip()

        if uploaded_file is not None:
            try:
                uploaded_text = extract_text(uploaded_file)

                if pasted_text.strip():
                    source += "\n\n" + uploaded_text
                else:
                    source = uploaded_text

            except Exception as e:
                st.error(f"File reading error: {e}")
                source = ""

        if not source.strip():

            st.warning(
                "Please upload a PDF/TXT file or paste some text."
            )

        elif len(source) > 1000000:

            st.error(
                "Your extracted content is too large. "
                "Please use a smaller document."
            )

        else:

            try:

                with st.spinner(
                    "Gemini AI is transforming your content..."
                ):

                    result = generate_content(
                        transformation,
                        source
                    )

                    st.session_state["result"] = result
                    st.session_state["transformation"] = transformation

                    save_history(
                        transformation,
                        result
                    )

                st.success("AI transformation completed successfully!")

            except Exception as e:

                st.error(
                    f"Generation failed: {str(e)}"
                )

    # DISPLAY RESULT

    if "result" in st.session_state:

        st.markdown("---")

        st.markdown("## 🎯 Generated Result")

        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True
        )

        st.markdown(st.session_state["result"])

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

        result = st.session_state["result"]
        selected = st.session_state["transformation"]

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "⬇️ Download TXT",
                data=result,
                file_name="generated_content.txt",
                mime="text/plain",
                use_container_width=True
            )

        with col2:

            docx_file = create_docx(
                result,
                selected
            )

            st.download_button(
                "⬇️ Download DOCX",
                data=docx_file,
                file_name="generated_content.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )


# ---------------- HISTORY PAGE ----------------

elif page == "📚 History":

    st.title("📚 Transformation History")

    records = get_history()

    if not records:

        st.info("No transformation history available yet.")

    else:

        for record in records:

            record_id, transformation, created_at = record

            with st.expander(
                f"{transformation} | {created_at}"
            ):

                old_result = get_history_result(record_id)

                st.markdown(old_result)

                st.download_button(
                    "Download Result",
                    data=old_result,
                    file_name=f"history_{record_id}.txt",
                    mime="text/plain",
                    key=f"download_{record_id}"
                )


# ---------------- ABOUT PAGE ----------------

elif page == "ℹ️ About":

    st.title("About This Platform")

    st.write("""
    GenAI Content Transformation Platform is an
    AI-powered application that transforms documents
    and text into useful learning and professional content.

    Features:

    - AI Summary
    - Quiz Generator
    - Report Generator
    - Study Notes Generator
    - Key Points Extractor
    - Question & Answers Generator

    Technology Stack:

    - Python
    - Streamlit
    - Google Gemini API
    - SQLite
    - PyPDF
    - Python DOCX
    """)

    st.success(
        "Built with Python, Streamlit and Generative AI."
    )
