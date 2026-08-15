import os
import streamlit as st
from dotenv import load_dotenv

# Load local environment variables
load_dotenv()

from utils.pdf_processor import extract_text_from_pdf, chunk_text
from utils.gemini_service import (
    call_gemini,
    extract_resume_profile,
    generate_interview_questions,
    evaluate_candidate_answer,
    generate_rag_answer,
    get_active_api_key
)
from utils.vector_store import FAISSVectorStore

# Configure Streamlit App Layout
st.set_page_config(
    page_title="AI Resume Interviewer & RAG Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# World-Class Sleek Dark Theme & Glassmorphic HUD CSS with High-Contrast Typography
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');
    
    :root {
        --bg-main: #080b12;
        --card-bg: rgba(17, 24, 39, 0.85);
        --card-border: rgba(255, 255, 255, 0.12);
        --accent-cyan: #38bdf8;
        --accent-purple: #a855f7;
        --text-primary: #ffffff !important;
        --text-secondary: #cbd5e1 !important;
        --text-muted: #94a3b8 !important;
    }

    /* Global Typography & Font Visibility */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: var(--bg-main) !important;
        color: #f8fafc !important;
        -webkit-font-smoothing: antialiased;
    }
    
    /* Ensure ALL Headings & Paragraphs are crisp and 100% visible */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em;
    }
    
    p, span, div, li, label, strong, em {
        color: #f1f5f9;
    }
    
    .stMarkdown, .stMarkdown p, .stMarkdown div {
        color: #f1f5f9 !important;
        font-size: 0.96rem;
        line-height: 1.6;
    }

    /* High Contrast Streamlit Tabs */
    button[data-baseweb="tab"] {
        background-color: rgba(30, 41, 59, 0.4) !important;
        border-radius: 10px 10px 0 0 !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        padding: 10px 20px !important;
        margin-right: 6px !important;
    }
    
    button[data-baseweb="tab"] p, button[data-baseweb="tab"] div, button[data-baseweb="tab"] span {
        color: #cbd5e1 !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] {
        background: rgba(99, 102, 241, 0.25) !important;
        border-color: #8b5cf6 !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #ffffff !important;
        font-weight: 800 !important;
    }

    /* Sidebar High Contrast Visibility */
    section[data-testid="stSidebar"] {
        background-color: rgba(11, 15, 25, 0.95) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 255, 255, 0.1) !important;
    }
    
    section[data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
    }
    
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3, 
    section[data-testid="stSidebar"] h4 {
        color: #ffffff !important;
    }

    /* Form Controls & Inputs */
    .stTextInput label, .stTextArea label, .stSelectbox label, .stSlider label, .stFileUploader label {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        margin-bottom: 6px !important;
    }
    
    .stTextInput input, .stTextArea textarea {
        background-color: rgba(15, 23, 42, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-size: 0.98rem !important;
        font-weight: 500 !important;
    }
    
    .stTextInput input::placeholder, .stTextArea textarea::placeholder {
        color: #94a3b8 !important;
    }

    /* Selectbox Dropdown Menu Contrast */
    div[data-baseweb="select"] {
        background-color: rgba(15, 23, 42, 0.95) !important;
        border-radius: 12px !important;
    }
    
    div[data-baseweb="select"] * {
        color: #ffffff !important;
    }
    
    div[data-baseweb="popover"], div[data-baseweb="menu"] {
        background-color: #0f172a !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
    }
    
    li[data-baseweb="menu-item"] * {
        color: #ffffff !important;
    }

    /* Expander Styling & High Contrast */
    div[data-testid="stExpander"] {
        background: rgba(15, 23, 42, 0.7) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 14px !important;
        margin: 12px 0 !important;
    }
    
    div[data-testid="stExpander"] summary {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 1.02rem !important;
    }
    
    div[data-testid="stExpander"] summary p, div[data-testid="stExpander"] summary span {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Metrics Styling */
    div[data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-size: 0.9rem !important;
        font-weight: 600 !important;
    }
    
    div[data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1.8rem !important;
        font-weight: 800 !important;
    }

    /* Hero Banner HUD */
    .hero-banner {
        background: linear-gradient(135deg, rgba(30, 27, 75, 0.75) 0%, rgba(15, 23, 42, 0.9) 50%, rgba(8, 47, 73, 0.75) 100%);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 20px;
        padding: 28px 34px;
        margin-bottom: 25px;
        backdrop-filter: blur(20px);
        box-shadow: 0 20px 40px -15px rgba(0, 0, 0, 0.7), inset 0 1px 0 rgba(255, 255, 255, 0.2);
        position: relative;
    }
    
    .hero-banner::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6366f1, #38bdf8, #ec4899);
        border-radius: 20px 20px 0 0;
    }

    .hero-title {
        font-family: 'Outfit', sans-serif;
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #ffffff !important;
        margin-bottom: 6px;
    }
    
    .hero-tagline {
        font-size: 1.08rem;
        color: #e2e8f0 !important;
        font-weight: 400;
        line-height: 1.6;
    }
    
    .status-dot {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background-color: #22c55e;
        box-shadow: 0 0 12px #22c55e;
        margin-right: 6px;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7); }
        70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(34, 197, 94, 0); }
        100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
    }

    /* Badges & Pills */
    .sleek-badge {
        display: inline-flex;
        align-items: center;
        background: rgba(99, 102, 241, 0.2);
        color: #c7d2fe !important;
        border: 1px solid rgba(165, 180, 252, 0.4);
        padding: 6px 14px;
        border-radius: 100px;
        font-size: 0.85rem;
        font-weight: 700;
        letter-spacing: 0.02em;
    }
    
    .skill-pill {
        display: inline-flex;
        align-items: center;
        background: rgba(15, 23, 42, 0.9);
        color: #38bdf8 !important;
        border: 1px solid rgba(56, 189, 248, 0.35);
        padding: 7px 16px;
        border-radius: 12px;
        font-size: 0.88rem;
        font-weight: 700;
        margin: 4px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    }

    /* Question HUD Card */
    .hud-question-card {
        background: linear-gradient(135deg, rgba(20, 27, 45, 0.95) 0%, rgba(13, 17, 28, 0.98) 100%);
        border: 1px solid rgba(139, 92, 246, 0.45);
        border-radius: 18px;
        padding: 26px 30px;
        margin: 20px 0;
        position: relative;
        box-shadow: 0 15px 35px -10px rgba(0, 0, 0, 0.6), 0 0 25px rgba(139, 92, 246, 0.2);
    }

    .hud-question-card::before {
        content: '';
        position: absolute;
        left: 0;
        top: 20px;
        bottom: 20px;
        width: 5px;
        background: linear-gradient(180deg, #8b5cf6, #38bdf8);
        border-radius: 0 4px 4px 0;
    }

    .round-meta {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 12px;
    }

    .round-pill {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: #ffffff !important;
        font-size: 0.8rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        padding: 4px 12px;
        border-radius: 6px;
    }

    .category-text {
        color: #cbd5e1 !important;
        font-size: 0.9rem;
        font-weight: 600;
    }

    .hud-question-title {
        font-family: 'Outfit', sans-serif;
        font-size: 1.4rem;
        font-weight: 700;
        color: #ffffff !important;
        line-height: 1.5;
        margin: 12px 0;
    }

    .hud-anchor-tip {
        background: rgba(30, 41, 59, 0.7);
        border: 1px dashed rgba(255, 255, 255, 0.25);
        border-radius: 10px;
        padding: 12px 16px;
        font-size: 0.92rem;
        color: #f1f5f9 !important;
        margin-top: 14px;
    }

    /* Live Audio Wave Graphic */
    .audio-waves {
        display: inline-flex;
        align-items: center;
        gap: 3px;
        height: 16px;
        margin-left: 8px;
    }
    .audio-bar {
        width: 3px;
        background: #38bdf8;
        border-radius: 3px;
        animation: wave 1.2s ease-in-out infinite alternate;
    }
    .audio-bar:nth-child(1) { height: 6px; animation-delay: 0.1s; }
    .audio-bar:nth-child(2) { height: 14px; animation-delay: 0.3s; }
    .audio-bar:nth-child(3) { height: 9px; animation-delay: 0.2s; }
    .audio-bar:nth-child(4) { height: 16px; animation-delay: 0.4s; }
    .audio-bar:nth-child(5) { height: 8px; animation-delay: 0.15s; }

    @keyframes wave {
        0% { height: 4px; }
        100% { height: 16px; }
    }

    /* Feedback HUD Cards */
    .eval-card {
        background: rgba(17, 24, 39, 0.9);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 16px;
        padding: 22px;
        margin: 16px 0;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4);
    }
    
    .score-dial {
        font-family: 'Outfit', sans-serif;
        font-size: 1.4rem;
        font-weight: 800;
        padding: 6px 18px;
        border-radius: 10px;
        display: inline-block;
        letter-spacing: -0.01em;
    }
    
    .score-dial-green {
        background: rgba(34, 197, 94, 0.2);
        color: #4ade80 !important;
        border: 1px solid rgba(34, 197, 94, 0.5);
        box-shadow: 0 0 20px rgba(34, 197, 94, 0.25);
    }
    
    .score-dial-yellow {
        background: rgba(234, 179, 8, 0.2);
        color: #facc15 !important;
        border: 1px solid rgba(234, 179, 8, 0.5);
        box-shadow: 0 0 20px rgba(234, 179, 8, 0.25);
    }
    
    .score-dial-red {
        background: rgba(239, 68, 68, 0.2);
        color: #f87171 !important;
        border: 1px solid rgba(239, 68, 68, 0.5);
        box-shadow: 0 0 20px rgba(239, 68, 68, 0.25);
    }

    .star-tip-box {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.15) 0%, rgba(217, 119, 6, 0.1) 100%);
        border: 1px solid rgba(245, 158, 11, 0.4);
        border-radius: 12px;
        padding: 16px 20px;
        margin-top: 14px;
    }

    /* Bento Grid Project Card */
    .bento-card {
        background: rgba(17, 24, 39, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 14px;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
    }

    /* RAG Citation Bubble */
    .citation-bubble {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-left: 4px solid #38bdf8;
        padding: 12px 18px;
        margin: 8px 0;
        border-radius: 0 10px 10px 0;
        font-size: 0.92rem;
        color: #f1f5f9 !important;
    }

    /* Button Contrast */
    .stButton>button {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        border-radius: 12px !important;
        color: #ffffff !important;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# Initialize Session State
def init_session_state():
    defaults = {
        "resume_processed": False,
        "resume_text": "",
        "resume_profile": None,
        "vector_store": None,
        "chunks": [],
        "interview_questions": [],
        "current_question_idx": 0,
        "interview_history": [],
        "qa_history": [],
        "interview_completed": False,
        "custom_api_key": ""
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session_state()


def main():
    # Sidebar Setup
    with st.sidebar:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 15px;">
                <span style="font-size: 1.8rem;">⚡</span>
                <div>
                    <h3 style="margin: 0; font-size: 1.25rem; font-weight: 800;">AI Engine</h3>
                    <p style="margin: 0; font-size: 0.75rem; color: #94a3b8;">Gemini 2.5 + FAISS Vector</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # API Key Section
        env_key = get_active_api_key()
        user_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=st.session_state.custom_api_key or (env_key if env_key else ""),
            placeholder="AIzaSy...",
            help="Free key available at https://aistudio.google.com/app/apikey"
        )

        # Demo Mode Toggle
        demo_mode = st.toggle("🧪 Demo Mode (No Key Needed)", value=False, help="Test the app immediately with built-in heuristic parsing and simulation without an API key.")

        if user_key and user_key.strip():
            st.session_state.custom_api_key = user_key.strip()
            st.markdown('<div class="sleek-badge"><span class="status-dot"></span> Gemini Connected</div>', unsafe_allow_html=True)
        elif demo_mode:
            st.markdown('<div class="sleek-badge" style="color: #38bdf8; border-color: #0284c7;"><span class="status-dot" style="background: #38bdf8; box-shadow: 0 0 10px #38bdf8;"></span> Demo Mode Active</div>', unsafe_allow_html=True)
        else:
            st.warning("⚠️ Enter Gemini Key or enable Demo Mode above.")
            st.markdown("[🔑 Get Free Gemini Key in 30s](https://aistudio.google.com/app/apikey)")

        st.markdown("---")
        st.markdown("#### 🎯 Role & Interview Persona")
        
        target_role = st.selectbox(
            "Target Role",
            [
                "Full Stack Developer",
                "Backend Engineer (Python / Go / Java)",
                "AI / Machine Learning Engineer",
                "Frontend Engineer (React / Next.js)",
                "Data Scientist / Analyst",
                "DevOps & Cloud Architect",
                "Technical Product Manager"
            ],
            index=0
        )
        
        difficulty = st.select_slider(
            "Target Seniority / Bar",
            options=["Entry-Level / Intern", "Junior (1-2 yrs)", "Mid-Level (3-5 yrs)", "Senior (5+ yrs)", "Staff / FAANG Bar Raiser"],
            value="Mid-Level (3-5 yrs)"
        )
        
        interview_tone = st.selectbox(
            "Interviewer Persona",
            [
                "Constructive & Encouraging Mentor",
                "Rigorous FAANG Technical Bar Raiser",
                "Fast-Paced Startup Founder",
                "Deep-Dive Architecture Specialist"
            ],
            index=1
        )

        st.markdown("---")
        st.markdown("#### 📄 Resume Intake")
        uploaded_file = st.file_uploader(
            "Upload Resume (PDF)",
            type=["pdf"],
            help="Upload your latest PDF resume to begin adaptive mock interviewing."
        )

        col_proc, col_rst = st.columns(2)
        with col_proc:
            process_btn = st.button("🚀 Start", type="primary", use_container_width=True)
        with col_rst:
            reset_btn = st.button("🔄 Reset", use_container_width=True)

        if reset_btn:
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            init_session_state()
            st.rerun()

        st.markdown("---")
        st.caption("AI-Powered Interview Bar Raiser • Built with Google Gemini & FAISS")

    # Main Hero Stage
    active_key = st.session_state.custom_api_key or env_key
    allow_execution = bool(active_key) or demo_mode

    st.markdown(
        f"""
        <div class="hero-banner">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 15px;">
                <div>
                    <div class="hero-title">⚡ AI Resume Interviewer & RAG Bar Raiser</div>
                    <div class="hero-tagline">
                        Real-time adaptive technical mock interviews tailored to your actual projects, 
                        instant STAR-framework evaluation, and grounded document intelligence.
                    </div>
                </div>
                <div>
                    <span class="sleek-badge" style="background: rgba(30,41,59,0.8); border-color: rgba(255,255,255,0.15);">
                        <span class="status-dot"></span> Ready for Interview
                    </span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Process Uploaded PDF
    if process_btn:
        if not uploaded_file:
            st.error("❌ Please upload a PDF resume file first.")
            return

        if not allow_execution:
            st.error("❌ Please provide a Gemini API Key in the sidebar or turn on **🧪 Demo Mode**.")
            return

        with st.spinner("⚡ Extracting text, building FAISS vector embeddings, and tailoring interview rounds..."):
            try:
                # 1. Extract Text
                docs = extract_text_from_pdf(uploaded_file)
                full_text = "\n\n".join([d["text"] for d in docs])
                st.session_state.resume_text = full_text

                # 2. Chunk Text
                chunks = chunk_text(docs, chunk_size=700, chunk_overlap=120)
                st.session_state.chunks = chunks

                # 3. Build FAISS Vector Index
                vstore = FAISSVectorStore(api_key=active_key)
                vstore.build_from_chunks(chunks)
                st.session_state.vector_store = vstore

                # 4. Extract Structured Profile
                profile = extract_resume_profile(full_text, api_key=active_key)
                st.session_state.resume_profile = profile

                # 5. Generate Tailored Interview Questions
                questions = generate_interview_questions(
                    full_text,
                    role=target_role,
                    difficulty=difficulty,
                    tone=interview_tone,
                    api_key=active_key
                )
                st.session_state.interview_questions = questions
                st.session_state.current_question_idx = 0
                st.session_state.interview_history = []
                st.session_state.interview_completed = False
                st.session_state.resume_processed = True

                st.success("✨ Resume parsed & indexed! Your interview session is active.")
                st.rerun()

            except Exception as e:
                st.error(f"Error processing resume: {str(e)}")

    # Main Navigation Tabs
    tab_interview, tab_profile, tab_rag, tab_scorecard = st.tabs([
        "🎙️ Live Mock Interview",
        "📊 Resume Intelligence",
        "💬 Document Q&A (RAG)",
        "📋 Candidate Scorecard"
    ])

    # -------------------------------------------------------------
    # TAB 1: LIVE MOCK INTERVIEW
    # -------------------------------------------------------------
    with tab_interview:
        if not st.session_state.resume_processed:
            st.markdown(
                """
                <div style="background: rgba(15,23,42,0.6); border: 1px dashed rgba(255,255,255,0.15); border-radius: 16px; padding: 40px 30px; text-align: center; margin-top: 10px;">
                    <span style="font-size: 3rem;">📄</span>
                    <h3 style="margin-top: 15px; font-weight: 700;">No Resume Uploaded Yet</h3>
                    <p style="color: #94a3b8; max-width: 500px; margin: 0 auto 20px auto;">
                        Upload your PDF resume in the sidebar and click <b>"🚀 Start"</b> to let Gemini formulate challenging, project-specific interview rounds.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            return

        questions = st.session_state.interview_questions
        curr_idx = st.session_state.current_question_idx
        total_q = len(questions)

        # Progress bar
        progress_val = min(1.0, float(curr_idx) / float(total_q)) if total_q > 0 else 0.0
        st.progress(progress_val, text=f"Interview Progress: Round {min(curr_idx + 1, total_q)} of {total_q}")

        # Active Interview State
        if curr_idx < total_q and not st.session_state.interview_completed:
            curr_q = questions[curr_idx]
            
            # Display Question HUD Card
            st.markdown(
                f"""
                <div class="hud-question-card">
                    <div class="round-meta">
                        <span class="round-pill">{curr_q.get('round', f'Round {curr_idx+1}')}</span>
                        <span class="category-text">🎯 {curr_q.get('category', 'Technical Mastery')}</span>
                        <span class="audio-waves">
                            <span class="audio-bar"></span>
                            <span class="audio-bar"></span>
                            <span class="audio-bar"></span>
                            <span class="audio-bar"></span>
                            <span class="audio-bar"></span>
                        </span>
                    </div>
                    <div class="hud-question-title">"{curr_q.get('question')}"</div>
                    <div class="hud-anchor-tip">
                        📌 <b>Resume Claim Verified:</b> {curr_q.get('resume_anchor', 'Stated project & skill claims')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Answer Form
            with st.form(key=f"answer_form_{curr_idx}"):
                user_answer = st.text_area(
                    "Your Answer:",
                    height=150,
                    placeholder="Structure your answer clearly: Explain the context, your specific technical contribution, trade-offs made, and business/performance impact...",
                    key=f"user_ans_input_{curr_idx}"
                )
                
                col_sub, col_skp = st.columns([4, 1])
                with col_sub:
                    submit_ans = st.form_submit_button("Submit Response 🚀", type="primary", use_container_width=True)
                with col_skp:
                    skip_ans = st.form_submit_button("Skip Round ⏩", use_container_width=True)

            if submit_ans:
                if not user_answer.strip():
                    st.warning("Please enter your answer or click Skip.")
                elif not allow_execution:
                    st.error("Please provide a Gemini API Key in the sidebar or enable Demo Mode.")
                else:
                    with st.spinner("🤖 Evaluating your response using STAR rubric & resume grounding..."):
                        try:
                            # Use RAG to get relevant context from resume for this question
                            relevant_chunks = []
                            if st.session_state.vector_store:
                                relevant_chunks = st.session_state.vector_store.similarity_search(curr_q.get("question", ""), k=3)
                            
                            chunk_context = "\n".join([c["text"] for c in relevant_chunks]) if relevant_chunks else st.session_state.resume_text

                            eval_res = evaluate_candidate_answer(
                                question_data=curr_q,
                                user_answer=user_answer,
                                resume_context=chunk_context,
                                role=target_role,
                                difficulty=difficulty,
                                api_key=active_key
                            )

                            # Save to history
                            st.session_state.interview_history.append({
                                "question_data": curr_q,
                                "user_answer": user_answer,
                                "evaluation": eval_res
                            })

                            # Advance question index
                            st.session_state.current_question_idx += 1
                            if st.session_state.current_question_idx >= total_q:
                                st.session_state.interview_completed = True
                            st.rerun()

                        except Exception as e:
                            st.error(f"Error during evaluation: {str(e)}")

            if skip_ans:
                st.session_state.interview_history.append({
                    "question_data": curr_q,
                    "user_answer": "[Candidate Skipped]",
                    "evaluation": {
                        "score": 0.0,
                        "rating": "No Hire",
                        "verdict_summary": "Round skipped without answer.",
                        "strengths": [],
                        "areas_for_improvement": ["Candidate opted to skip."],
                        "ideal_answer_tip": curr_q.get("evaluation_criteria", "Address the question directly with technical examples."),
                        "interviewer_reaction": "Understood. Moving forward."
                    }
                })
                st.session_state.current_question_idx += 1
                if st.session_state.current_question_idx >= total_q:
                    st.session_state.interview_completed = True
                st.rerun()

        else:
            st.success("🎉 **Interview Complete!** All rounds concluded. View your detailed report in the **Candidate Scorecard** tab.")
            if st.button("🔄 Retake Interview Session"):
                st.session_state.current_question_idx = 0
                st.session_state.interview_history = []
                st.session_state.interview_completed = False
                st.rerun()

        # Display Completed Rounds with Real-time STAR Feedback
        if st.session_state.interview_history:
            st.markdown("### 💬 Completed Rounds & STAR Evaluation")
            for item in reversed(st.session_state.interview_history):
                q_info = item["question_data"]
                u_ans = item["user_answer"]
                eval_data = item["evaluation"]
                score = eval_data.get("score", 0.0)

                score_class = "score-dial-green" if score >= 8.0 else ("score-dial-yellow" if score >= 6.0 else "score-dial-red")

                with st.expander(f"📍 {q_info.get('round', 'Round')} — Score: {score}/10 ({eval_data.get('rating', 'Hire')})", expanded=True):
                    st.markdown(f"**Interviewer:** *\"{q_info.get('question')}\"*")
                    st.markdown(f"**Your Response:** *\"{u_ans}\"*")
                    
                    st.markdown(
                        f"""
                        <div class="eval-card">
                            <span class="score-dial {score_class}">{score} / 10 • {eval_data.get('rating', 'Hire')}</span>
                            <p style="margin-top: 12px; color: #cbd5e1; font-size: 0.95rem;">
                                <b>Verdict:</b> {eval_data.get('verdict_summary', '')}
                            </p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    col_str, col_imp = st.columns(2)
                    with col_str:
                        st.markdown("##### ✅ Demonstrating Strengths:")
                        for s in eval_data.get("strengths", []):
                            st.markdown(f"* {s}")
                    with col_imp:
                        st.markdown("##### 💡 Opportunities for Improvement:")
                        for imp in eval_data.get("areas_for_improvement", []):
                            st.markdown(f"* {imp}")

                    if eval_data.get("ideal_answer_tip"):
                        st.markdown(
                            f"""
                            <div class="star-tip-box">
                                <span style="font-weight: 700; color: #f59e0b;">👑 Top 1% Candidate Strategy:</span><br>
                                <span style="color: #fde68a; font-size: 0.92rem;">{eval_data.get('ideal_answer_tip')}</span>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

    # -------------------------------------------------------------
    # TAB 2: RESUME INTELLIGENCE & SKILLS
    # -------------------------------------------------------------
    with tab_profile:
        if not st.session_state.resume_processed:
            st.info("👈 Upload a resume in the sidebar to view candidate intelligence.")
        else:
            prof = st.session_state.resume_profile or {}
            
            col_l, col_r = st.columns([1, 2])
            with col_l:
                st.markdown(
                    f"""
                    <div class="bento-card">
                        <h2 style="margin: 0; font-weight: 800;">👤 {prof.get('candidate_name', 'Candidate')}</h2>
                        <p style="color: #a855f7; font-weight: 600; margin: 4px 0 14px 0;">{prof.get('headline', 'Software Engineer')}</p>
                        <div style="font-size: 0.9rem; color: #94a3b8; line-height: 1.8;">
                            <div>⏱️ <b>Experience:</b> {prof.get('years_of_experience', 'N/A')}</div>
                            <div>🎓 <b>Education:</b> {prof.get('education', 'N/A')}</div>
                            <div>⚡ <b>Indexed Chunks:</b> {len(st.session_state.chunks)} vectors in FAISS</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col_r:
                st.markdown(
                    f"""
                    <div class="bento-card">
                        <h4 style="margin: 0 0 10px 0; color: #38bdf8;">📝 Executive Summary</h4>
                        <p style="color: #cbd5e1; font-size: 0.95rem; line-height: 1.6; margin: 0;">
                            {prof.get('summary', 'No summary available.')}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.markdown("---")
            st.markdown("### 🛠️ Identified Technical & Core Competencies")
            skills_html = "".join([f'<span class="skill-pill">{s}</span>' for s in prof.get("top_skills", [])])
            st.markdown(f'<div>{skills_html}</div>', unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("### 🚀 Project Impact Breakdown")
            for proj in prof.get("key_projects", []):
                st.markdown(
                    f"""
                    <div class="bento-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                            <h4 style="margin: 0; color: #f8fafc;">• {proj.get('name', 'Project')}</h4>
                            <span class="sleek-badge" style="background: rgba(56,189,248,0.15); border-color: rgba(56,189,248,0.3); color: #38bdf8;">
                                {proj.get('tech_stack', 'Stack')}
                            </span>
                        </div>
                        <p style="color: #94a3b8; font-size: 0.9rem; margin-top: 8px; margin-bottom: 0;">
                            <b>Impact:</b> {proj.get('impact', 'N/A')}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    # -------------------------------------------------------------
    # TAB 3: DOCUMENT Q&A (RAG DEEP DIVE)
    # -------------------------------------------------------------
    with tab_rag:
        st.markdown("### 💬 Grounded Resume Q&A (Anti-Hallucination RAG)")
        st.caption("Ask anything about this candidate. Responses are strictly synthesized from retrieved FAISS vector chunks with exact page citations.")

        if not st.session_state.resume_processed:
            st.info("👈 Upload and process a resume in the sidebar first.")
        else:
            query = st.chat_input("Ask a question about this resume (e.g. 'What backend frameworks and databases are used?')...")
            
            if query:
                if not allow_execution:
                    st.error("Please provide your Gemini API key in the sidebar or enable Demo Mode.")
                else:
                    with st.spinner("🔎 Searching FAISS vector database & synthesizing answer..."):
                        try:
                            # 1. Similarity Search via FAISS
                            retrieved = st.session_state.vector_store.similarity_search(query, k=4)
                            # 2. Generate grounded answer
                            rag_res = generate_rag_answer(query, retrieved, api_key=active_key)
                            
                            st.session_state.qa_history.append({
                                "query": query,
                                "answer": rag_res["answer"],
                                "sources": rag_res["sources"]
                            })
                        except Exception as e:
                            st.error(f"Error during retrieval: {str(e)}")

            # Display RAG Chat History
            for item in reversed(st.session_state.qa_history):
                with st.chat_message("user"):
                    st.write(item["query"])
                with st.chat_message("assistant", avatar="⚡"):
                    st.markdown(item["answer"])
                    if item.get("sources"):
                        with st.expander("📚 Retrieved Source References (FAISS)", expanded=False):
                            for src in item["sources"]:
                                st.markdown(f'<div class="citation-bubble">📑 {src}</div>', unsafe_allow_html=True)

    # -------------------------------------------------------------
    # TAB 4: INTERVIEW SCORECARD & FEEDBACK
    # -------------------------------------------------------------
    with tab_scorecard:
        st.markdown("### 📋 Final Interview Scorecard & Hiring Recommendation")
        
        if not st.session_state.interview_history:
            st.info("No completed rounds yet. Submit answers in the **🎙️ Live Mock Interview** tab to generate your candidate scorecard.")
        else:
            history = st.session_state.interview_history
            scores = [h["evaluation"].get("score", 0.0) for h in history if h["evaluation"].get("score") is not None]
            avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

            overall_class = "score-dial-green" if avg_score >= 8.0 else ("score-dial-yellow" if avg_score >= 6.0 else "score-dial-red")
            
            recommendation = "Strong Hire (Top 10%)" if avg_score >= 8.5 else (
                "Hire (Solid Competency)" if avg_score >= 7.0 else (
                    "Lean Hire (Needs Practice in Specific Areas)" if avg_score >= 5.5 else "No Hire (Substantial Gaps)"
                )
            )

            col_sc1, col_sc2, col_sc3 = st.columns(3)
            with col_sc1:
                st.metric(label="Overall Candidate Score", value=f"{avg_score} / 10")
            with col_sc2:
                st.metric(label="Rounds Evaluated", value=f"{len(history)} / {len(st.session_state.interview_questions)}")
            with col_sc3:
                st.metric(label="Hiring Recommendation", value=recommendation)

            st.markdown("---")
            st.markdown("#### Round-by-Round Breakdown")
            
            table_data = []
            for h in history:
                q_info = h["question_data"]
                eval_info = h["evaluation"]
                table_data.append({
                    "Round": q_info.get("round", "Round"),
                    "Category": q_info.get("category", "Tech"),
                    "Score (/10)": eval_info.get("score", 0.0),
                    "Rating": eval_info.get("rating", "N/A"),
                    "Verdict": eval_info.get("verdict_summary", "")
                })

            st.dataframe(table_data, use_container_width=True)

            # Generate downloadable report
            report_text = f"# Candidate Mock Interview Performance Report\n\n"
            report_text += f"**Overall Score:** {avg_score} / 10\n"
            report_text += f"**Recommendation:** {recommendation}\n\n"
            report_text += "## Detailed Round Breakdown\n"
            for h in history:
                report_text += f"\n### {h['question_data'].get('round')}\n"
                report_text += f"**Question:** {h['question_data'].get('question')}\n\n"
                report_text += f"**Candidate Answer:** {h['user_answer']}\n\n"
                report_text += f"**Score:** {h['evaluation'].get('score')}/10 | **Rating:** {h['evaluation'].get('rating')}\n"
                report_text += f"**Verdict:** {h['evaluation'].get('verdict_summary')}\n"
                report_text += f"**Top 1% Strategy:** {h['evaluation'].get('ideal_answer_tip')}\n\n"

            st.download_button(
                "📥 Download Performance Report (Markdown)",
                data=report_text,
                file_name="interview_performance_report.md",
                mime="text/markdown"
            )

if __name__ == "__main__":
    main()
