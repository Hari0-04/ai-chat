import os
import base64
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
    page_title="SPIDER-MAN // AI KNOWLEDGE ENGINE",
    page_icon="🕷️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load and Base64 Encode Spider-Man Background Image
def get_base64_image(image_path: str) -> str:
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return ""

BG_BASE64 = get_base64_image("static/spider_bg.jpg")

# ==============================================================================
# SPIDER-MAN: BRAND NEW DAY CINEMATIC THEME CSS
# ==============================================================================
SPIDER_MAN_THEME_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;700;800;900&family=Bangers&family=Space+Grotesk:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    :root {{
        --red-crimson: #E50914;
        --red-bright: #FF1E2D;
        --red-dark: #5C0008;
        --gold-glow: #FCD34D;
        --blue-accent: #1677FF;
        --text-white: #FFFFFF;
        --text-muted: #CBD5E1;
    }}

    /* Full Background with Spider-Man Web Artwork Overlay */
    .stApp {{
        background: linear-gradient(rgba(10, 2, 4, 0.75), rgba(10, 2, 4, 0.88)),
                    url("data:image/jpeg;base64,{BG_BASE64}") no-repeat center center fixed !important;
        background-size: cover !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: var(--text-white) !important;
    }}

    /* Comic & Cinematic Header Typography */
    h1, .comic-title {{
        font-family: 'Orbitron', sans-serif !important;
        text-transform: uppercase;
        letter-spacing: 0.05em !important;
        color: #ffffff !important;
    }}

    h2, h3, h4 {{
        font-family: 'Space Grotesk', sans-serif !important;
        color: #ffffff !important;
        font-weight: 700 !important;
    }}

    p, span, div, li, label, strong {{
        color: #f1f5f9;
    }}

    /* Sidebar Crimson Lab Styling */
    section[data-testid="stSidebar"] {{
        background: rgba(15, 4, 7, 0.92) !important;
        backdrop-filter: blur(24px) !important;
        border-right: 2px solid rgba(229, 9, 20, 0.4) !important;
        box-shadow: 10px 0 35px rgba(92, 0, 8, 0.6) !important;
    }}

    section[data-testid="stSidebar"] * {{
        color: #f8fafc !important;
    }}

    section[data-testid="stSidebar"] hr {{
        border-color: rgba(255, 30, 45, 0.3) !important;
    }}

    /* Hero Banner - Spider-Man Cinematic Title */
    .spider-hero-banner {{
        background: linear-gradient(135deg, rgba(35, 5, 10, 0.85) 0%, rgba(18, 4, 8, 0.92) 50%, rgba(8, 12, 28, 0.85) 100%);
        border: 2px solid rgba(255, 30, 45, 0.5);
        border-radius: 18px;
        padding: 26px 34px;
        margin-bottom: 24px;
        backdrop-filter: blur(20px);
        box-shadow: 0 15px 40px -10px rgba(0, 0, 0, 0.9), 0 0 30px rgba(229, 9, 20, 0.35);
        position: relative;
        overflow: hidden;
    }}

    .spider-hero-banner::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #E50914, #FCD34D, #1677FF, #E50914);
        box-shadow: 0 0 14px #FF1E2D;
    }}

    .hero-brand {{
        font-family: 'Orbitron', sans-serif;
        font-size: 2.5rem;
        font-weight: 900;
        letter-spacing: 0.04em;
        background: linear-gradient(135deg, #ffffff 0%, #ff4d5a 40%, #fbbf24 80%, #60a5fa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 6px;
    }}

    .hero-subtitle {{
        font-size: 1.05rem;
        color: #e2e8f0 !important;
        font-weight: 500;
        line-height: 1.5;
    }}

    .status-tag-online {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(229, 9, 20, 0.2);
        color: #ffffff !important;
        border: 1px solid rgba(255, 30, 45, 0.6);
        padding: 5px 14px;
        border-radius: 100px;
        font-family: 'Orbitron', monospace;
        font-size: 0.75rem;
        font-weight: 800;
        box-shadow: 0 0 14px rgba(229, 9, 20, 0.4);
    }}

    .pulse-glow-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #FF1E2D;
        box-shadow: 0 0 10px #FF1E2D;
        animation: spiderPulse 1.8s infinite;
    }}

    @keyframes spiderPulse {{
        0% {{ transform: scale(0.9); box-shadow: 0 0 0 0 rgba(255, 30, 45, 0.8); }}
        70% {{ transform: scale(1.15); box-shadow: 0 0 0 8px rgba(255, 30, 45, 0); }}
        100% {{ transform: scale(0.9); box-shadow: 0 0 0 0 rgba(255, 30, 45, 0); }}
    }}

    /* Spider-Web Dividers */
    .spider-divider {{
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 15px;
        margin: 20px 0;
        color: rgba(255, 30, 45, 0.7);
        font-size: 0.9rem;
        letter-spacing: 0.2em;
        font-family: 'Orbitron', monospace;
    }}

    .divider-line {{
        flex: 1;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255, 30, 45, 0.7), transparent);
    }}

    /* Question HUD Card with Spider Crimson Border */
    .spider-question-card {{
        background: linear-gradient(135deg, rgba(25, 6, 10, 0.94) 0%, rgba(14, 4, 8, 0.98) 100%);
        border: 1px solid rgba(255, 30, 45, 0.5);
        border-left: 6px solid var(--red-bright);
        border-radius: 16px;
        padding: 24px 28px;
        margin: 18px 0;
        box-shadow: 0 12px 35px -5px rgba(0, 0, 0, 0.8), 0 0 30px rgba(229, 9, 20, 0.25);
    }}

    .round-meta-pill {{
        background: linear-gradient(135deg, #E50914, #991b1b);
        color: #ffffff !important;
        font-family: 'Orbitron', sans-serif;
        font-size: 0.75rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        padding: 4px 12px;
        border-radius: 6px;
        border: 1px solid rgba(255, 255, 255, 0.3);
    }}

    .spider-question-text {{
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.35rem;
        font-weight: 700;
        color: #ffffff !important;
        line-height: 1.5;
        margin: 12px 0;
    }}

    .spider-anchor-tip {{
        background: rgba(10, 2, 4, 0.85);
        border: 1px dashed rgba(251, 191, 36, 0.45);
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 0.9rem;
        color: #fef08a !important;
        margin-top: 12px;
    }}

    /* STAR Evaluation HUD Cards */
    .spider-eval-card {{
        background: rgba(18, 5, 8, 0.92);
        border: 1px solid rgba(255, 30, 45, 0.35);
        border-radius: 14px;
        padding: 22px;
        margin: 14px 0;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.6);
    }}

    .score-badge-hud {{
        font-family: 'Orbitron', monospace;
        font-size: 1.35rem;
        font-weight: 900;
        padding: 6px 18px;
        border-radius: 8px;
        display: inline-block;
        letter-spacing: 0.05em;
    }}

    .score-green {{
        background: rgba(34, 197, 94, 0.2);
        color: #4ade80 !important;
        border: 1px solid rgba(34, 197, 94, 0.6);
        box-shadow: 0 0 16px rgba(34, 197, 94, 0.35);
    }}

    .score-yellow {{
        background: rgba(234, 179, 8, 0.2);
        color: #facc15 !important;
        border: 1px solid rgba(234, 179, 8, 0.6);
        box-shadow: 0 0 16px rgba(234, 179, 8, 0.35);
    }}

    .score-red {{
        background: rgba(229, 9, 20, 0.25);
        color: #ff4d5a !important;
        border: 1px solid rgba(229, 9, 20, 0.6);
        box-shadow: 0 0 16px rgba(229, 9, 20, 0.4);
    }}

    .spider-strategy-box {{
        background: linear-gradient(135deg, rgba(229, 9, 20, 0.15) 0%, rgba(251, 191, 36, 0.1) 100%);
        border: 1px solid rgba(251, 191, 36, 0.4);
        border-radius: 10px;
        padding: 14px 18px;
        margin-top: 14px;
        color: #fef08a !important;
    }}

    /* Bento Grid & Skill Pills */
    .spider-skill-pill {{
        display: inline-flex;
        align-items: center;
        background: rgba(25, 6, 10, 0.9);
        color: #ffffff !important;
        border: 1px solid rgba(255, 30, 45, 0.4);
        padding: 6px 14px;
        border-radius: 8px;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 0.88rem;
        font-weight: 700;
        margin: 4px;
        transition: all 0.25s ease;
    }}

    .spider-skill-pill:hover {{
        border-color: #FCD34D;
        background: rgba(229, 9, 20, 0.3);
        transform: translateY(-2px);
        box-shadow: 0 4px 14px rgba(229, 9, 20, 0.5);
    }}

    .spider-bento-card {{
        background: rgba(18, 5, 8, 0.9);
        border: 1px solid rgba(255, 30, 45, 0.3);
        border-radius: 14px;
        padding: 22px 26px;
        margin-bottom: 14px;
        box-shadow: 0 6px 25px rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(16px);
    }}

    /* Grounded Citation Card */
    .spider-citation-pill {{
        background: rgba(15, 5, 10, 0.9);
        border: 1px solid rgba(255, 30, 45, 0.4);
        border-left: 4px solid var(--red-bright);
        padding: 12px 18px;
        margin: 8px 0;
        border-radius: 0 10px 10px 0;
        font-size: 0.92rem;
        color: #f8fafc !important;
    }}

    /* Spider Red Action Buttons */
    .stButton>button {{
        font-family: 'Orbitron', sans-serif !important;
        font-weight: 900 !important;
        font-size: 0.9rem !important;
        letter-spacing: 0.08em !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        background: linear-gradient(135deg, #FF1E2D 0%, #E50914 50%, #5C0008 100%) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        box-shadow: 0 4px 25px rgba(229, 9, 20, 0.5) !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }}

    .stButton>button:hover {{
        transform: scale(1.04) !important;
        box-shadow: 0 6px 30px rgba(255, 30, 45, 0.8) !important;
        border-color: #FCD34D !important;
    }}

    /* Navigation Tabs */
    button[data-baseweb="tab"] {{
        background-color: rgba(18, 5, 8, 0.75) !important;
        border-radius: 8px 8px 0 0 !important;
        border: 1px solid rgba(255, 30, 45, 0.2) !important;
        padding: 10px 20px !important;
        margin-right: 6px !important;
    }}

    button[data-baseweb="tab"] p {{
        font-family: 'Orbitron', sans-serif !important;
        font-size: 0.82rem !important;
        font-weight: 800 !important;
        color: #94a3b8 !important;
        letter-spacing: 0.05em;
    }}

    button[data-baseweb="tab"][aria-selected="true"] {{
        background: rgba(229, 9, 20, 0.35) !important;
        border-color: var(--red-bright) !important;
        border-bottom: 3px solid var(--red-bright) !important;
    }}

    button[data-baseweb="tab"][aria-selected="true"] p {{
        color: #ffffff !important;
    }}

    /* Form Inputs */
    .stTextInput input, .stTextArea textarea {{
        background-color: rgba(12, 3, 5, 0.95) !important;
        border: 1px solid rgba(255, 30, 45, 0.4) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-size: 0.98rem !important;
    }}

    .stTextInput input:focus, .stTextArea textarea:focus {{
        border-color: var(--red-bright) !important;
        box-shadow: 0 0 0 3px rgba(255, 30, 45, 0.3) !important;
    }}

    /* Expanders */
    div[data-testid="stExpander"] {{
        background: rgba(15, 4, 7, 0.85) !important;
        border: 1px solid rgba(255, 30, 45, 0.3) !important;
        border-radius: 10px !important;
        margin: 12px 0 !important;
    }}

    div[data-testid="stExpander"] summary {{
        color: #ffffff !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
    }}
</style>
"""
st.markdown(SPIDER_MAN_THEME_CSS, unsafe_allow_html=True)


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
    # Sidebar Spider Lab HUD
    with st.sidebar:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 15px;">
                <span style="font-size: 2rem;">🕷️</span>
                <div>
                    <h3 style="margin: 0; font-size: 1.15rem; font-weight: 900; font-family: 'Orbitron', sans-serif; color: #FF1E2D;">SPIDER-MAN</h3>
                    <p style="margin: 0; font-size: 0.75rem; color: #FCD34D; font-family: 'Space Grotesk', sans-serif;">BRAND NEW DAY // AI</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### ⚡ NEURAL CORE // API")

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
        demo_mode = st.toggle("🧪 DEMO PROTOCOL (No Key Required)", value=False, help="Engage instant offline neural simulation without an API key.")

        if user_key and user_key.strip():
            st.session_state.custom_api_key = user_key.strip()
            st.markdown('<div class="status-tag-online"><span class="pulse-glow-dot"></span> GEMINI LINK ACTIVE</div>', unsafe_allow_html=True)
        elif demo_mode:
            st.markdown('<div class="status-tag-online" style="border-color: #FCD34D; color: #FCD34D;"><span class="pulse-glow-dot" style="background: #FCD34D;"></span> SIMULATION ACTIVE</div>', unsafe_allow_html=True)
        else:
            st.warning("⚠️ Connect Gemini Key or engage DEMO PROTOCOL above.")
            st.markdown("[🔑 Get Free API Key](https://aistudio.google.com/app/apikey)")

        st.markdown("---")
        st.markdown("#### 🎯 MISSION PARAMETERS")
        
        target_role = st.selectbox(
            "Target Discipline",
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
            "Difficulty Level",
            options=["Entry-Level / Intern", "Junior (1-2 yrs)", "Mid-Level (3-5 yrs)", "Senior (5+ yrs)", "Staff / FAANG Bar Raiser"],
            value="Mid-Level (3-5 yrs)"
        )
        
        interview_tone = st.selectbox(
            "Interviewer Protocol",
            [
                "Constructive & Encouraging Mentor",
                "Rigorous FAANG Technical Bar Raiser",
                "Fast-Paced Startup Founder",
                "Deep-Dive Architecture Specialist"
            ],
            index=1
        )

        st.markdown("---")
        st.markdown("#### 📄 DOCUMENT VAULT // INTAKE")
        uploaded_file = st.file_uploader(
            "Upload Target PDF Resume",
            type=["pdf"],
            help="Upload your latest PDF resume to formulate adaptive interview rounds."
        )

        col_proc, col_rst = st.columns(2)
        with col_proc:
            process_btn = st.button("CONNECT ➤", type="primary", use_container_width=True)
        with col_rst:
            reset_btn = st.button("RESET ↺", use_container_width=True)

        if reset_btn:
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            init_session_state()
            st.rerun()

        st.markdown("---")
        st.caption("SPIDER-MAN // BRAND NEW DAY AI KNOWLEDGE ENGINE")

    # Main Hero Stage
    active_key = st.session_state.custom_api_key or env_key
    allow_execution = bool(active_key) or demo_mode

    st.markdown(
        f"""
        <div class="spider-hero-banner">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 15px;">
                <div>
                    <div class="hero-brand">SPIDER-MAN // BRAND NEW DAY</div>
                    <div class="hero-subtitle">
                        AI-Powered Retrieval-Augmented Generation & Technical Mock Interview Bar Raiser.
                    </div>
                </div>
                <div>
                    <span class="status-tag-online">
                        <span class="pulse-glow-dot"></span> NEURAL WEB ACTIVE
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
            st.error("❌ Target document required. Please upload a PDF resume in the sidebar.")
            return

        if not allow_execution:
            st.error("❌ Provide a Gemini API Key or activate DEMO PROTOCOL in the sidebar.")
            return

        with st.spinner("🕸️ SHOOTING WEBS: Parsing pages, constructing FAISS vector matrix, and generating round protocols..."):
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

                st.success("🕸️ WEB CONNECTED: Document indexed. Ready for mock interview.")
                st.rerun()

            except Exception as e:
                st.error(f"Error initializing knowledge matrix: {str(e)}")

    # Main Navigation Tabs
    tab_interview, tab_profile, tab_rag, tab_scorecard = st.tabs([
        "🎙️ LIVE MOCK INTERVIEW",
        "📊 RESUME INTELLIGENCE",
        "💬 SPIDER-NET RAG Q&A",
        "📋 MISSION SCORECARD"
    ])

    # -------------------------------------------------------------
    # TAB 1: LIVE MOCK INTERVIEW
    # -------------------------------------------------------------
    with tab_interview:
        if not st.session_state.resume_processed:
            st.markdown(
                """
                <div style="background: rgba(18,5,8,0.85); border: 1px dashed rgba(255,30,45,0.4); border-radius: 16px; padding: 40px 30px; text-align: center; margin-top: 10px;">
                    <div style="font-size: 3rem; margin-bottom: 10px;">🕷️</div>
                    <h3 style="font-family: 'Orbitron', sans-serif; color: #ffffff;">STANDBY // NO RESUME ATTACHED</h3>
                    <p style="color: #cbd5e1; max-width: 480px; margin: 0 auto 15px auto; font-family: 'Space Grotesk', sans-serif;">
                        Upload a PDF resume in the sidebar and press <b>"CONNECT ➤"</b> to initialize your tailored technical interview protocol.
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
        st.progress(progress_val, text=f"COMBAT PROTOCOL: Round {min(curr_idx + 1, total_q)} of {total_q}")

        # Active Interview State
        if curr_idx < total_q and not st.session_state.interview_completed:
            curr_q = questions[curr_idx]
            
            # Display Question HUD Card
            st.markdown(
                f"""
                <div class="spider-question-card">
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                        <span class="round-meta-pill">{curr_q.get('round', f'Round {curr_idx+1}')}</span>
                        <span style="color: #FCD34D; font-weight: 700; font-family: 'Space Grotesk', sans-serif;">🎯 {curr_q.get('category', 'Technical Mastery')}</span>
                    </div>
                    <div class="spider-question-text">"{curr_q.get('question')}"</div>
                    <div class="spider-anchor-tip">
                        📌 <b>VERIFIED RESUME ANCHOR:</b> {curr_q.get('resume_anchor', 'Candidate project & technical stack claims')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Answer Form
            with st.form(key=f"answer_form_{curr_idx}"):
                user_answer = st.text_area(
                    "Your Answer Transmission:",
                    height=140,
                    placeholder="Articulate your solution clearly: Frame the context, your exact technical architecture, trade-offs analyzed, and quantified results...",
                    key=f"user_ans_input_{curr_idx}"
                )
                
                col_sub, col_skp = st.columns([4, 1])
                with col_sub:
                    submit_ans = st.form_submit_button("TRANSMIT ANSWER ➤", type="primary", use_container_width=True)
                with col_skp:
                    skip_ans = st.form_submit_button("SKIP ROUND ⏩", use_container_width=True)

            if submit_ans:
                if not user_answer.strip():
                    st.warning("Please type your response or skip.")
                elif not allow_execution:
                    st.error("Please connect your API Key or enable Demo Protocol in the sidebar.")
                else:
                    with st.spinner("🕷️ ANALYZING RESPONSE: Scanning STAR telemetry and validating claims..."):
                        try:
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

                            st.session_state.interview_history.append({
                                "question_data": curr_q,
                                "user_answer": user_answer,
                                "evaluation": eval_res
                            })

                            st.session_state.current_question_idx += 1
                            if st.session_state.current_question_idx >= total_q:
                                st.session_state.interview_completed = True
                            st.rerun()

                        except Exception as e:
                            st.error(f"Error during neural evaluation: {str(e)}")

            if skip_ans:
                st.session_state.interview_history.append({
                    "question_data": curr_q,
                    "user_answer": "[Candidate Skipped]",
                    "evaluation": {
                        "score": 0.0,
                        "rating": "No Hire",
                        "verdict_summary": "Round skipped without candidate response.",
                        "strengths": [],
                        "areas_for_improvement": ["Candidate opted to pass on this question."],
                        "ideal_answer_tip": curr_q.get("evaluation_criteria", "Provide technical depth and architecture rationale."),
                        "interviewer_reaction": "Protocol logged. Moving to next topic."
                    }
                })
                st.session_state.current_question_idx += 1
                if st.session_state.current_question_idx >= total_q:
                    st.session_state.interview_completed = True
                st.rerun()

        else:
            st.success("🎉 **MISSION COMPLETE!** All interview protocols finished. Review your telemetry in the **MISSION SCORECARD** tab.")
            if st.button("🔄 RESTART MISSION PROTOCOL"):
                st.session_state.current_question_idx = 0
                st.session_state.interview_history = []
                st.session_state.interview_completed = False
                st.rerun()

        # Display Completed Rounds with Real-time STAR Feedback
        if st.session_state.interview_history:
            st.markdown(
                """
                <div class="spider-divider">
                    <div class="divider-line"></div>
                    <span>◉ COMPLETED PROTOCOLS // TELEMETRY</span>
                    <div class="divider-line"></div>
                </div>
                """,
                unsafe_allow_html=True
            )

            for item in reversed(st.session_state.interview_history):
                q_info = item["question_data"]
                u_ans = item["user_answer"]
                eval_data = item["evaluation"]
                score = eval_data.get("score", 0.0)

                score_class = "score-green" if score >= 8.0 else ("score-yellow" if score >= 6.0 else "score-red")

                with st.expander(f"📍 {q_info.get('round', 'Round')} — SCORE: {score}/10 ({eval_data.get('rating', 'Hire')})", expanded=True):
                    st.markdown(f"**Interviewer:** *\"{q_info.get('question')}\"*")
                    st.markdown(f"**Your Transmission:** *\"{u_ans}\"*")
                    
                    st.markdown(
                        f"""
                        <div class="spider-eval-card">
                            <span class="score-badge-hud {score_class}">{score} / 10 • {eval_data.get('rating', 'Hire')}</span>
                            <p style="margin-top: 10px; font-size: 0.95rem; color: #ffffff;">
                                <b>Tactical Verdict:</b> {eval_data.get('verdict_summary', '')}
                            </p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    col_str, col_imp = st.columns(2)
                    with col_str:
                        st.markdown("##### ✅ Core Strengths Logged:")
                        for s in eval_data.get("strengths", []):
                            st.markdown(f"* {s}")
                    with col_imp:
                        st.markdown("##### 💡 Critical Optimization Areas:")
                        for imp in eval_data.get("areas_for_improvement", []):
                            st.markdown(f"* {imp}")

                    if eval_data.get("ideal_answer_tip"):
                        st.markdown(
                            f"""
                            <div class="spider-strategy-box">
                                <span style="font-weight: 700; font-family: 'Orbitron', sans-serif;">👑 TOP 1% CANDIDATE BLUEPRINT:</span><br>
                                <span style="font-size: 0.92rem;">{eval_data.get('ideal_answer_tip')}</span>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

    # -------------------------------------------------------------
    # TAB 2: RESUME INTELLIGENCE & SKILLS
    # -------------------------------------------------------------
    with tab_profile:
        if not st.session_state.resume_processed:
            st.info("👈 Upload and connect a resume in the sidebar to extract candidate intelligence.")
        else:
            prof = st.session_state.resume_profile or {}
            
            col_l, col_r = st.columns([1, 2])
            with col_l:
                st.markdown(
                    f"""
                    <div class="spider-bento-card" style="border-left: 4px solid var(--red-bright);">
                        <h2 style="margin: 0; font-weight: 800;">👤 {prof.get('candidate_name', 'Candidate')}</h2>
                        <p style="font-weight: 700; margin: 4px 0 14px 0; color: #FCD34D; font-family: 'Space Grotesk', sans-serif;">{prof.get('headline', 'Software Engineer')}</p>
                        <div style="font-size: 0.92rem; line-height: 1.8; color: #f1f5f9;">
                            <div>⏱️ <b>Experience:</b> {prof.get('years_of_experience', 'N/A')}</div>
                            <div>🎓 <b>Education:</b> {prof.get('education', 'N/A')}</div>
                            <div>🕸️ <b>FAISS Vectors:</b> {len(st.session_state.chunks)} indexed chunks</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col_r:
                st.markdown(
                    f"""
                    <div class="spider-bento-card">
                        <h4 style="margin: 0 0 10px 0; color: #FF1E2D;">📝 Executive Summary</h4>
                        <p style="font-size: 0.95rem; line-height: 1.6; margin: 0; color: #f1f5f9;">
                            {prof.get('summary', 'No summary available.')}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.markdown(
                """
                <div class="spider-divider">
                    <div class="divider-line"></div>
                    <span>🛠️ EXTRACTED COMPETENCIES & TECH MATRIX</span>
                    <div class="divider-line"></div>
                </div>
                """,
                unsafe_allow_html=True
            )

            skills_html = "".join([f'<span class="spider-skill-pill">🕸️ {s}</span>' for s in prof.get("top_skills", [])])
            st.markdown(f'<div>{skills_html}</div>', unsafe_allow_html=True)

            st.markdown(
                """
                <div class="spider-divider">
                    <div class="divider-line"></div>
                    <span>🚀 VERIFIED PROJECT IMPACT MATRIX</span>
                    <div class="divider-line"></div>
                </div>
                """,
                unsafe_allow_html=True
            )

            for proj in prof.get("key_projects", []):
                st.markdown(
                    f"""
                    <div class="spider-bento-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                            <h4 style="margin: 0; color: #ffffff;">• {proj.get('name', 'Project')}</h4>
                            <span class="spider-skill-pill" style="border-color: #FCD34D; color: #FCD34D !important;">
                                {proj.get('tech_stack', 'Stack')}
                            </span>
                        </div>
                        <p style="font-size: 0.9rem; margin-top: 8px; margin-bottom: 0; color: #cbd5e1;">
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
        st.markdown("### 💬 SPIDER-NET GROUNDED DOCUMENT Q&A")
        st.caption("Ask arbitrary questions about this document. Grounded strictly with FAISS sub-millisecond retrieval & exact page citations.")

        if not st.session_state.resume_processed:
            st.info("👈 Upload and process a PDF in the sidebar first.")
        else:
            query = st.chat_input("Ask about candidate architecture, tech stack, experience...")
            
            if query:
                if not allow_execution:
                    st.error("Please provide your Gemini API key in the sidebar or enable Demo Protocol.")
                else:
                    with st.spinner("🕸️ RETRIEVING CHUNKS: Scanning vector space & synthesizing grounded response..."):
                        try:
                            retrieved = st.session_state.vector_store.similarity_search(query, k=4)
                            rag_res = generate_rag_answer(query, retrieved, api_key=active_key)
                            
                            st.session_state.qa_history.append({
                                "query": query,
                                "answer": rag_res["answer"],
                                "sources": rag_res["sources"]
                            })
                        except Exception as e:
                            st.error(f"Error during neural retrieval: {str(e)}")

            # Display RAG Chat History
            for item in reversed(st.session_state.qa_history):
                with st.chat_message("user"):
                    st.write(item["query"])
                with st.chat_message("assistant", avatar="🕷️"):
                    st.markdown(item["answer"])
                    if item.get("sources"):
                        with st.expander("📚 RETRIEVED SOURCES // CITATION MATRIX", expanded=False):
                            for src in item["sources"]:
                                st.markdown(f'<div class="spider-citation-pill">📄 {src}</div>', unsafe_allow_html=True)

    # -------------------------------------------------------------
    # TAB 4: INTERVIEW SCORECARD & FEEDBACK
    # -------------------------------------------------------------
    with tab_scorecard:
        st.markdown("### 📋 MISSION SCORECARD & PERFORMANCE TELEMETRY")
        
        if not st.session_state.interview_history:
            st.info("No mission protocols completed yet. Transmit answers in the **LIVE MOCK INTERVIEW** tab.")
        else:
            history = st.session_state.interview_history
            scores = [h["evaluation"].get("score", 0.0) for h in history if h["evaluation"].get("score") is not None]
            avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

            recommendation = "Strong Hire (Top 10% Talent)" if avg_score >= 8.5 else (
                "Hire (Proven Technical Bar)" if avg_score >= 7.0 else (
                    "Lean Hire (Needs Practice in Specific Areas)" if avg_score >= 5.5 else "No Hire (Substantial Gaps)"
                )
            )

            col_sc1, col_sc2, col_sc3 = st.columns(3)
            with col_sc1:
                st.metric(label="Overall Tactical Score", value=f"{avg_score} / 10")
            with col_sc2:
                st.metric(label="Protocols Evaluated", value=f"{len(history)} / {len(st.session_state.interview_questions)}")
            with col_sc3:
                st.metric(label="Hiring Recommendation", value=recommendation)

            st.markdown("---")
            st.markdown("#### Tactical Round-by-Round Log")
            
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
                "📥 DOWNLOAD MISSION TELEMETRY REPORT (MD)",
                data=report_text,
                file_name="mission_interview_report.md",
                mime="text/markdown"
            )

if __name__ == "__main__":
    main()
