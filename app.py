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
    page_title="AI Resume Interviewer & RAG Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-End Modern Styling (Glassmorphism, Gradient Badges, Dark Theme)
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Header Gradient & Hero Card */
    .hero-container {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(168, 85, 247, 0.1) 50%, rgba(6, 182, 212, 0.15) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px 30px;
        margin-bottom: 25px;
        backdrop-filter: blur(12px);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.25);
    }
    
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #60a5fa, #a78bfa, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    
    .hero-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        font-weight: 400;
        margin-bottom: 0px;
    }
    
    /* Status Badge */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        border: 1px solid rgba(74, 222, 128, 0.3);
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    
    /* Skill Pill */
    .skill-pill {
        display: inline-block;
        background: rgba(99, 102, 241, 0.15);
        color: #818cf8;
        border: 1px solid rgba(129, 140, 248, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 3px 4px;
        transition: all 0.2s ease;
    }
    
    .skill-pill:hover {
        background: rgba(99, 102, 241, 0.3);
        transform: translateY(-1px);
    }
    
    /* Question Card */
    .question-box {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%);
        border: 1px solid rgba(129, 140, 248, 0.4);
        border-left: 5px solid #8b5cf6;
        border-radius: 12px;
        padding: 20px;
        margin: 18px 0;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    
    .question-badge {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
        color: #a78bfa;
        margin-bottom: 6px;
    }
    
    .question-text {
        font-size: 1.15rem;
        font-weight: 600;
        color: #f8fafc;
        line-height: 1.5;
    }
    
    .question-hint {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-top: 8px;
    }
    
    /* Feedback Card */
    .feedback-card {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 18px;
        margin-top: 12px;
    }
    
    .score-badge {
        font-size: 1.1rem;
        font-weight: 800;
        padding: 4px 14px;
        border-radius: 8px;
        display: inline-block;
    }
    
    .score-high {
        background: rgba(34, 197, 94, 0.2);
        color: #4ade80;
        border: 1px solid #22c55e;
    }
    
    .score-mid {
        background: rgba(234, 179, 8, 0.2);
        color: #facc15;
        border: 1px solid #eab308;
    }
    
    .score-low {
        background: rgba(239, 68, 68, 0.2);
        color: #f87171;
        border: 1px solid #ef4444;
    }
    
    /* Source Pill */
    .source-box {
        background: rgba(30, 41, 59, 0.5);
        border-left: 3px solid #38bdf8;
        padding: 10px 14px;
        margin: 8px 0;
        border-radius: 0 8px 8px 0;
        font-size: 0.88rem;
        color: #cbd5e1;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# Initialize Streamlit Session State
def init_session_state():
    defaults = {
        "resume_processed": False,
        "resume_text": "",
        "resume_profile": None,
        "vector_store": None,
        "chunks": [],
        "interview_questions": [],
        "current_question_idx": 0,
        "interview_history": [],  # List of {question, answer, evaluation}
        "qa_history": [],         # List of {user, bot, sources}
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
        st.markdown("### ⚡ AI Engine & Settings")
        
        # API Key Section
        env_key = get_active_api_key()
        user_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=st.session_state.custom_api_key or (env_key if env_key else ""),
            placeholder="AIzaSy...",
            help="Get your free Gemini API key at https://aistudio.google.com/app/apikey"
        )
        
        # Demo Mode Toggle
        demo_mode = st.toggle("🧪 Demo Mode (No Key Needed)", value=False, help="Test the app immediately with built-in heuristic parsing and simulation without an API key.")

        if user_key and user_key.strip():
            st.session_state.custom_api_key = user_key.strip()
            st.markdown('<div class="status-badge">⚡ Gemini Connected</div>', unsafe_allow_html=True)
        elif demo_mode:
            st.markdown('<div class="status-badge" style="color: #38bdf8; border-color: #0284c7; background: rgba(56,189,248,0.15)">🧪 Demo Mode Active</div>', unsafe_allow_html=True)
        else:
            st.warning("⚠️ Enter your Gemini API Key or turn on **Demo Mode** above.")
            st.markdown("""
            **How to get a FREE key (30 seconds):**
            1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
            2. Click **Create API Key**
            3. Copy & paste it above!
            """)

        st.markdown("---")
        st.markdown("### 🎯 Interview Configuration")
        
        target_role = st.selectbox(
            "Target Role",
            [
                "Full Stack Developer",
                "Backend Engineer (Python / Node / Java)",
                "AI / Machine Learning Engineer",
                "Frontend Engineer (React / Vue)",
                "Data Scientist / Analyst",
                "DevOps / Cloud Engineer",
                "Product Manager"
            ],
            index=0
        )
        
        difficulty = st.select_slider(
            "Experience Level / Difficulty",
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
        st.markdown("### 📄 Resume Upload")
        uploaded_file = st.file_uploader(
            "Upload your Resume (PDF)",
            type=["pdf"],
            help="Upload your latest PDF resume to generate tailored interview questions."
        )

        col_proc, col_rst = st.columns(2)
        with col_proc:
            process_btn = st.button("🚀 Start Interview", type="primary", use_container_width=True)
        with col_rst:
            reset_btn = st.button("🔄 Reset All", use_container_width=True)

        if reset_btn:
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            init_session_state()
            st.rerun()

        st.markdown("---")
        st.caption("Powered by Google Gemini & FAISS Vector Index")

    # Main Hero Header
    active_key = st.session_state.custom_api_key or env_key
    allow_execution = bool(active_key) or demo_mode

    st.markdown(
        f"""
        <div class="hero-container">
            <div class="hero-title">🤖 AI Resume Interviewer & RAG Assistant</div>
            <p class="hero-subtitle">
                Upload your resume to experience an adaptive, real-time AI mock interview tailored to your actual projects, 
                get instant STAR-method feedback, and explore your document with grounded RAG Q&A.
            </p>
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

        with st.spinner("🔍 Parsing resume, generating embeddings, and preparing interview questions..."):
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

                st.success("✅ Resume analyzed successfully! Your mock interview is ready.")
                st.rerun()

            except Exception as e:
                st.error(f"Error processing resume: {str(e)}")

    # Main Tabs Interface
    tab_interview, tab_profile, tab_rag, tab_scorecard = st.tabs([
        "🎙️ Live Mock Interview",
        "📊 Resume Intelligence",
        "💬 Document Q&A (RAG)",
        "📋 Interview Scorecard & Feedback"
    ])

    # -------------------------------------------------------------
    # TAB 1: LIVE MOCK INTERVIEW
    # -------------------------------------------------------------
    with tab_interview:
        if not st.session_state.resume_processed:
            st.info("👈 Upload your resume PDF in the sidebar and click **'🚀 Start Interview'** to begin.")
            
            # Quick Preview Card for first time users
            st.markdown("### How it works:")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("#### 1. Upload & Chunk")
                st.write("We extract your resume text, split into semantic chunks, and build a local FAISS vector index.")
            with col2:
                st.markdown("#### 2. Adaptive Questions")
                st.write("Gemini inspects your actual tech stack and projects to formulate challenging, role-specific questions.")
            with col3:
                st.markdown("#### 3. Real-Time Feedback")
                st.write("Every answer is evaluated with constructive tips, strengths, scores, and an ideal STAR answer breakdown.")
            return

        questions = st.session_state.interview_questions
        curr_idx = st.session_state.current_question_idx
        total_q = len(questions)

        # Progress bar
        progress_val = min(1.0, float(curr_idx) / float(total_q)) if total_q > 0 else 0.0
        st.progress(progress_val, text=f"Interview Progress: Round {min(curr_idx + 1, total_q)} of {total_q}")

        # If interview is still active
        if curr_idx < total_q and not st.session_state.interview_completed:
            curr_q = questions[curr_idx]
            
            # Display Current Question
            st.markdown(
                f"""
                <div class="question-box">
                    <div class="question-badge">{curr_q.get('round', f'Round {curr_idx+1}')} • {curr_q.get('category', 'Technical')}</div>
                    <div class="question-text">"{curr_q.get('question')}"</div>
                    <div class="question-hint">🎯 <b>Tested Anchor:</b> {curr_q.get('resume_anchor', 'Resume Claims')}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Candidate Answer Input Form
            with st.form(key=f"answer_form_{curr_idx}"):
                user_answer = st.text_area(
                    "Your Answer:",
                    height=140,
                    placeholder="Structure your answer clearly. Tip: Mention the situation, technical decisions, trade-offs, and final impact...",
                    key=f"user_ans_input_{curr_idx}"
                )
                
                col_sub, col_skp = st.columns([4, 1])
                with col_sub:
                    submit_ans = st.form_submit_button("Submit Answer 🚀", type="primary", use_container_width=True)
                with col_skp:
                    skip_ans = st.form_submit_button("Skip ⏩", use_container_width=True)

            if submit_ans:
                if not user_answer.strip():
                    st.warning("Please type an answer or click Skip.")
                elif not allow_execution:
                    st.error("Please provide a Gemini API Key in the sidebar or enable Demo Mode.")
                else:
                    with st.spinner("🤖 Interviewer is evaluating your response..."):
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
                    "user_answer": "[Skipped by candidate]",
                    "evaluation": {
                        "score": 0.0,
                        "rating": "No Hire",
                        "verdict_summary": "Question skipped.",
                        "strengths": [],
                        "areas_for_improvement": ["Candidate chose not to answer this question."],
                        "ideal_answer_tip": curr_q.get("evaluation_criteria", "Provide a structured response."),
                        "interviewer_reaction": "Let's move on to the next topic."
                    }
                })
                st.session_state.current_question_idx += 1
                if st.session_state.current_question_idx >= total_q:
                    st.session_state.interview_completed = True
                st.rerun()

        else:
            st.success("🎉 **Interview Complete!** You have completed all rounds. Check the **Interview Scorecard** tab for your full performance breakdown.")
            if st.button("🔄 Retake / Restart Interview"):
                st.session_state.current_question_idx = 0
                st.session_state.interview_history = []
                st.session_state.interview_completed = False
                st.rerun()

        # Display Completed Rounds History with Feedback
        if st.session_state.interview_history:
            st.markdown("### 💬 Completed Interview Rounds & Real-time Feedback")
            for item in reversed(st.session_state.interview_history):
                q_info = item["question_data"]
                u_ans = item["user_answer"]
                eval_data = item["evaluation"]
                score = eval_data.get("score", 0.0)

                score_class = "score-high" if score >= 8.0 else ("score-mid" if score >= 6.0 else "score-low")

                with st.expander(f"📍 {q_info.get('round', 'Round')} — Score: {score}/10 ({eval_data.get('rating', 'Hire')})", expanded=True):
                    st.markdown(f"**Interviewer:** *\"{q_info.get('question')}\"*")
                    st.markdown(f"**Your Answer:** *\"{u_ans}\"*")
                    
                    st.markdown(
                        f"""
                        <div class="feedback-card">
                            <span class="score-badge {score_class}">Score: {score} / 10 • {eval_data.get('rating', 'Hire')}</span>
                            <p style="margin-top: 10px; color: #cbd5e1;"><b>Interviewer Verdict:</b> {eval_data.get('verdict_summary', '')}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    col_str, col_imp = st.columns(2)
                    with col_str:
                        st.markdown("##### ✅ Strengths:")
                        for s in eval_data.get("strengths", []):
                            st.markdown(f"* {s}")
                    with col_imp:
                        st.markdown("##### 💡 Areas to Sharpen:")
                        for imp in eval_data.get("areas_for_improvement", []):
                            st.markdown(f"* {imp}")

                    if eval_data.get("ideal_answer_tip"):
                        st.info(f"💡 **Top 1% Candidate Strategy:** {eval_data.get('ideal_answer_tip')}")

    # -------------------------------------------------------------
    # TAB 2: RESUME INTELLIGENCE & SKILLS
    # -------------------------------------------------------------
    with tab_profile:
        if not st.session_state.resume_processed:
            st.info("👈 Upload a resume in the sidebar to extract candidate intelligence.")
        else:
            prof = st.session_state.resume_profile or {}
            
            col_left, col_right = st.columns([1, 2])
            with col_left:
                st.markdown(f"### 👤 {prof.get('candidate_name', 'Candidate')}")
                st.caption(f"💼 **{prof.get('headline', 'Software Engineer')}**")
                st.write(f"⏱️ **Experience:** {prof.get('years_of_experience', 'N/A')}")
                st.write(f"🎓 **Education:** {prof.get('education', 'N/A')}")
                st.write(f"📄 **Chunks Indexed in FAISS:** {len(st.session_state.chunks)}")

            with col_right:
                st.markdown("### 📝 Executive Summary")
                st.write(prof.get("summary", "No summary available."))

            st.markdown("---")
            st.markdown("### 🛠️ Identified Technical & Core Skills")
            skills_html = "".join([f'<span class="skill-pill">{s}</span>' for s in prof.get("top_skills", [])])
            st.markdown(f'<div>{skills_html}</div>', unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("### 🚀 Highlighted Projects")
            for proj in prof.get("key_projects", []):
                st.markdown(f"**• {proj.get('name', 'Project')}** — `{proj.get('tech_stack', 'Stack')}`")
                st.caption(f"Impact: {proj.get('impact', 'N/A')}")

    # -------------------------------------------------------------
    # TAB 3: DOCUMENT Q&A (RAG DEEP DIVE)
    # -------------------------------------------------------------
    with tab_rag:
        st.markdown("### 💬 Ask Questions About the Uploaded Resume (Grounded RAG)")
        st.caption("Answers are strictly synthesized using retrieved FAISS vector chunks with exact page source references.")

        if not st.session_state.resume_processed:
            st.info("👈 Please upload and process a PDF in the sidebar first.")
        else:
            query = st.chat_input("Ask a question about this candidate's resume (e.g. 'What databases has the candidate used?')...")
            
            if query:
                if not allow_execution:
                    st.error("Please provide your Gemini API key in the sidebar or enable Demo Mode.")
                else:
                    with st.spinner("🔎 Searching vector database & synthesizing answer..."):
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
                with st.chat_message("assistant", avatar="🤖"):
                    st.markdown(item["answer"])
                    if item.get("sources"):
                        with st.expander("📚 Retrieved Source References (FAISS)", expanded=False):
                            for src in item["sources"]:
                                st.markdown(f'<div class="source-box">📑 {src}</div>', unsafe_allow_html=True)

    # -------------------------------------------------------------
    # TAB 4: INTERVIEW SCORECARD & FEEDBACK
    # -------------------------------------------------------------
    with tab_scorecard:
        st.markdown("### 📋 Candidate Evaluation Scorecard")
        
        if not st.session_state.interview_history:
            st.info("No interview rounds completed yet. Answer questions in the **Live Mock Interview** tab to generate your scorecard.")
        else:
            history = st.session_state.interview_history
            scores = [h["evaluation"].get("score", 0.0) for h in history if h["evaluation"].get("score") is not None]
            avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

            overall_class = "score-high" if avg_score >= 8.0 else ("score-mid" if avg_score >= 6.0 else "score-low")
            
            recommendation = "Strong Hire (Top 10%)" if avg_score >= 8.5 else (
                "Hire (Solid Competency)" if avg_score >= 7.0 else (
                    "Lean Hire (Needs Practice in Specific Areas)" if avg_score >= 5.5 else "No Hire (Substantial Gaps)"
                )
            )

            col_sc1, col_sc2, col_sc3 = st.columns(3)
            with col_sc1:
                st.metric(label="Overall Candidate Score", value=f"{avg_score} / 10")
            with col_sc2:
                st.metric(label="Rounds Completed", value=f"{len(history)} / {len(st.session_state.interview_questions)}")
            with col_sc3:
                st.metric(label="Hiring Recommendation", value=recommendation)

            st.markdown("---")
            st.markdown("#### Round-by-Round Breakdown Table")
            
            table_data = []
            for h in history:
                q_info = h["question_data"]
                eval_info = h["evaluation"]
                table_data.append({
                    "Round": q_info.get("round", "Round"),
                    "Category": q_info.get("category", "Tech"),
                    "Score (/10)": eval_info.get("score", 0.0),
                    "Rating": eval_info.get("rating", "N/A"),
                    "Key Takeaway": eval_info.get("verdict_summary", "")
                })

            st.dataframe(table_data, use_container_width=True)

            # Generate downloadable report
            report_text = f"# Candidate Mock Interview Report\n\n"
            report_text += f"**Overall Score:** {avg_score} / 10\n"
            report_text += f"**Recommendation:** {recommendation}\n\n"
            report_text += "## Detailed Rounds\n"
            for h in history:
                report_text += f"\n### {h['question_data'].get('round')}\n"
                report_text += f"**Question:** {h['question_data'].get('question')}\n\n"
                report_text += f"**Candidate Answer:** {h['user_answer']}\n\n"
                report_text += f"**Score:** {h['evaluation'].get('score')}/10 | **Rating:** {h['evaluation'].get('rating')}\n"
                report_text += f"**Feedback:** {h['evaluation'].get('verdict_summary')}\n"
                report_text += f"**Tip:** {h['evaluation'].get('ideal_answer_tip')}\n\n"

            st.download_button(
                "📥 Download Interview Performance Report (Markdown)",
                data=report_text,
                file_name="interview_performance_report.md",
                mime="text/markdown"
            )

if __name__ == "__main__":
    main()
