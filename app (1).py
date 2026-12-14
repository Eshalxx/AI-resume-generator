import streamlit as st
import os
from groq import Groq
from pypdf import PdfReader
from docx import Document

# PAGE CONFIGURATION
st.set_page_config(
    page_title="ResumeAI - Smart Resume Assistant",
    page_icon="📄",
    layout="wide"
)

# CUSTOM DESIGN
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #101426, #171b35);
    color: white;
}
.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #a78bfa;
}
.subtitle {
    color: #b8bfd8;
    font-size: 17px;
}
div.stButton > button {
    background: linear-gradient(90deg, #7c3aed, #4f46e5);
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
    width: 100%;
}
div.stButton > button:hover {
    background: #6d28d9;
    color: white;
}
section[data-testid="stSidebar"] {
    background-color: #151a30;
}
.result-box {
    background: #202744;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #444b70;
}
</style>
""", unsafe_allow_html=True)


# GROQ API CONNECTION
def get_client():
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return None

    return Groq(api_key=api_key)


# EXTRACT TEXT FROM RESUME
def extract_text(file):
    file_type = file.name.split(".")[-1].lower()

    if file_type == "pdf":
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text

    elif file_type == "docx":
        document = Document(file)
        return "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

    elif file_type == "txt":
        return file.getvalue().decode("utf-8", errors="replace")

    return ""


# GROQ AI FUNCTION
def ask_ai(prompt):
    client = get_client()

    if client is None:
        st.error("Please add your Groq API key in Streamlit Secrets.")
        return None

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are a professional AI Resume Assistant.
                    Analyze resumes carefully.
                    Give honest, practical and professional suggestions.
                    Never invent qualifications, experience or skills.
                    Use clear headings and bullet points.
                    """
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.4,
            max_completion_tokens=3000
        )

        return response.choices[0].message.content

    except Exception as e:
        st.error(f"AI Error: {e}")
        return None


# HEADER
st.markdown(
    '<div class="main-title">✦ ResumeAI Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your personal AI-powered career partner. '
    'Build a stronger resume and move closer to your dream job.</div>',
    unsafe_allow_html=True
)

st.write("")

# SIDEBAR
with st.sidebar:
    st.markdown("## ✦ ResumeAI")
    st.write("Your smart career companion.")
    st.divider()

    st.markdown("### Navigation")
    st.markdown("""
    - 📄 Resume Analyzer
    - 🎯 ATS Score Checker
    - ✨ Resume Improver
    - 💼 Job Matcher
    """)

    st.divider()
    st.caption("Powered by Groq AI")

# RESUME UPLOAD
st.markdown("### 📤 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Choose your resume",
    type=["pdf", "docx", "txt"]
)

resume_text = ""

if uploaded_file:
    try:
        resume_text = extract_text(uploaded_file)

        if resume_text.strip():
            st.success("Resume uploaded and processed successfully!")
            st.caption(f"File: {uploaded_file.name}")
            st.text_area(
                "Extracted Resume Text",
                resume_text,
                height=150
            )
        else:
            st.warning("No readable text found in this file.")

    except Exception as e:
        st.error(f"Unable to read resume: {e}")

st.divider()

# MAIN FEATURES
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Resume Analysis",
    "🎯 ATS Checker",
    "✨ Resume Improver",
    "💼 Job Matcher"
])


# TAB 1: RESUME ANALYSIS
with tab1:
    st.markdown("### 📊 Complete Resume Analysis")
    st.write("Discover your resume's strengths and weaknesses.")

    if st.button("Analyze My Resume", key="analyze"):
        if not resume_text.strip():
            st.warning("Please upload your resume first.")
        else:
            with st.spinner("AI is analyzing your resume..."):
                result = ask_ai(
                    "Analyze this resume. Provide:\n"
                    "1. Overall impression\n"
                    "2. Key strengths\n"
                    "3. Weaknesses\n"
                    "4. Missing information\n"
                    "5. Professional recommendations\n\n"
                    f"RESUME:\n{resume_text}"
                )

                if result:
                    st.markdown("### Analysis Results")
                    st.markdown(result)


# TAB 2: ATS CHECKER
with tab2:
    st.markdown("### 🎯 ATS Compatibility Checker")
    st.write("Check your resume against common ATS standards.")

    if st.button("Check ATS Score", key="ats"):
        if not resume_text.strip():
            st.warning("Please upload your resume first.")
        else:
            with st.spinner("Calculating estimated ATS compatibility..."):
                result = ask_ai(
                    "Evaluate this resume for ATS compatibility. "
                    "Give an estimated score out of 100. "
                    "Explain that it is an approximate AI assessment, "
                    "not a score from an actual ATS system. "
                    "Evaluate formatting, keywords, skills, headings, "
                    "experience and readability. Give improvement tips.\n\n"
                    f"RESUME:\n{resume_text}"
                )

                if result:
                    st.markdown("### ATS Results")
                    st.markdown(result)


# TAB 3: RESUME IMPROVER
with tab3:
    st.markdown("### ✨ Improve Your Resume")
    st.write("Transform ordinary resume content into professional writing.")

    improvement = st.selectbox(
        "What would you like to improve?",
        [
            "Professional Summary",
            "Work Experience",
            "Skills Section",
            "Entire Resume"
        ]
    )

    if st.button("Improve My Resume", key="improve"):
        if not resume_text.strip():
            st.warning("Please upload your resume first.")
        else:
            with st.spinner("Improving your resume..."):
                result = ask_ai(
                    f"Improve the following resume section: {improvement}. "
                    "Make it professional, clear and impactful. "
                    "Use strong action verbs and measurable results "
                    "where the original information supports them. "
                    "Do not invent facts or achievements.\n\n"
                    f"RESUME:\n{resume_text}"
                )

                if result:
                    st.markdown("### Improved Resume Content")
                    st.markdown(result)
                    st.download_button(
                        "⬇️ Download Improved Content",
                        result,
                        file_name="improved_resume.txt",
                        mime="text/plain"
                    )


# TAB 4: JOB MATCHER
with tab4:
    st.markdown("### 💼 Job Description Matcher")
    st.write("Find out how well your resume matches your target job.")

    job_description = st.text_area(
        "Paste the Job Description",
        placeholder="Paste the job requirements here...",
        height=200
    )

    if st.button("Match My Resume", key="match"):
        if not resume_text.strip():
            st.warning("Please upload your resume first.")
        elif not job_description.strip():
            st.warning("Please enter a job description.")
        else:
            with st.spinner("Comparing resume with job requirements..."):
                result = ask_ai(
                    "Compare this resume with the following job description.\n"
                    "Provide:\n"
                    "1. Estimated match percentage\n"
                    "2. Matching skills\n"
                    "3. Missing skills and keywords\n"
                    "4. Experience gaps\n"
                    "5. Recommendations to improve the match\n\n"
                    f"RESUME:\n{resume_text}\n\n"
                    f"JOB DESCRIPTION:\n{job_description}"
                )

                if result:
                    st.markdown("### Job Matching Results")
                    st.markdown(result)


# FOOTER
st.divider()

st.markdown(
    "<center style='color:#929bbd;'>"
    "✦ ResumeAI Assistant | Powered by Groq AI "
    "| Built with Streamlit"
    "</center>",
    unsafe_allow_html=True
)
