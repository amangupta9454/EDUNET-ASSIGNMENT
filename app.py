import os
import streamlit as st
import datetime
from chatbot import AdmissionChatbot
from generate_mock_pdfs import generate_all_pdfs

# 1. Page Configuration (University Theme & Responsive Width)
st.set_page_config(
    page_title="CampusGuide AI – College Admission Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Aggressive CSS Injection for Dark Theme Enforcement & Fluid Mobile Responsiveness
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    /* --- SECTION A: STRICT BACKGROUND & COLOR OVERRIDES (LIGHT THEME BLOCKER) --- */
    /* Force main viewports and sticky footer wrappers to dark slate */
    [data-testid="stAppViewContainer"], 
    [data-testid="stHeader"], 
    [data-testid="stBottom"],
    .stApp, 
    .main, 
    .stAppViewContainer, 
    .stMainBlockContainer,
    .stBottom {
        background-color: #0B132B !important;
        color: #F1F5F9 !important;
    }
    
    /* Force sidebar dark carbon background */
    [data-testid="stSidebar"], 
    section[data-testid="stSidebar"], 
    [data-testid="stSidebarUserContent"],
    [data-testid="stSidebarHeader"] {
        background-color: #070B19 !important;
        border-right: 1px solid #1E293B !important;
        color: #E2E8F0 !important;
    }
    
    /* Exclude elements inside buttons from generic white text rule to avoid white-on-white text */
    p:not(button *), 
    li, 
    label, 
    h1, 
    h2, 
    h3, 
    h4, 
    h5, 
    h6, 
    .stMarkdown:not(button *) {
        color: #F1F5F9 !important;
    }
    
    /* Specific span overrides excluding anything inside a button */
    span:not(button *):not([class*="BaseButton"]) {
        color: #F1F5F9 !important;
    }
    
    /* --- SECTION B: PREMIUM DARK SLATE BUTTONS (Suggested FAQ Chips & Forms) --- */
    .stButton button {
        background-color: #162238 !important;
        color: #F8FAFC !important;
        border: 1px solid #2563EB !important;
        border-radius: 10px !important;
        padding: 12px 18px !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
    }
    
    .stButton button:hover {
        background-color: #1D4ED8 !important;
        border-color: #60A5FA !important;
        color: #FFFFFF !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 15px rgba(29, 78, 216, 0.4) !important;
    }
    
    /* Ensure text inside buttons inherits parent color states perfectly */
    .stButton button span, 
    .stButton button p,
    .stButton button div {
        color: inherit !important;
        font-weight: 600 !important;
    }
    
    /* Ensure Streamlit form labels and input fields have clear dark styling and high-contrast text */
    .stTextInput label, .stSelectbox label {
        color: #CBD5E1 !important;
        font-weight: 500 !important;
    }
    
    .stTextInput input, .stSelectbox div[role="combobox"] {
        background-color: #1E293B !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
    }
    
    /* Chat Input Area overrides */
    div[data-testid="stChatInput"] {
        background-color: #0B132B !important;
    }
    
    div[data-testid="stChatInput"] textarea {
        background-color: #162238 !important;
        color: #F8FAFC !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }

    /* Expander boxes dark theme sync */
    .conda-expand, .st-emotion-cache-1f3w0pt, .st-emotion-cache-p5msec {
        background-color: #0F172A !important;
        border: 1px solid #1E293B !important;
    }

    /* --- SECTION C: HERO HEADINGS & PROMINENT DIVIDERS --- */
    .hero-container {
        background: linear-gradient(135deg, rgba(13, 59, 102, 0.7) 0%, rgba(28, 37, 65, 0.8) 100%);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
    }
    
    .hero-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #60A5FA, #F59E0B);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
        letter-spacing: -0.5px;
    }
    
    .hero-subtitle {
        font-size: 1.15rem;
        color: #94A3B8 !important;
        font-weight: 500;
    }

    .glowing-divider {
        height: 3px;
        background: linear-gradient(90deg, transparent, #3B82F6, #F59E0B, transparent);
        border-radius: 2px;
        margin-bottom: 25px;
    }

    /* --- SECTION D: HIGHLY RESPONSIVE METRICS GRID (FLEX-BASED) --- */
    .metrics-flex {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        margin-bottom: 25px;
        width: 100%;
    }
    
    .metric-flex-item {
        flex: 1 1 220px;
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.25);
        transition: transform 0.2s ease;
    }
    
    .metric-flex-item:hover {
        transform: translateY(-2px);
        border-color: rgba(96, 165, 250, 0.2);
    }
    
    .metric-flex-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #F59E0B !important;
    }
    
    .metric-flex-label {
        font-size: 0.76rem;
        color: #94A3B8 !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 4px;
        font-weight: 600;
    }

    /* --- SECTION E: IMMERSIVE CHAT BUBBLES WITH MAX-WIDTH CONSTRAINTS --- */
    .chat-container {
        width: 100%;
        margin-bottom: 16px;
        display: flex;
        flex-direction: column;
    }
    
    /* User: elegant indigo speech bubble right aligned */
    .user-bubble {
        background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 100%);
        border: 1px solid rgba(59, 130, 246, 0.35);
        border-radius: 16px 16px 2px 16px;
        padding: 14px 18px;
        margin: 4px 0 4px auto;
        width: fit-content;
        max-width: 85%;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(29, 78, 216, 0.2);
        animation: slideInRight 0.25s ease;
    }
    
    /* Assistant: dark carbon card with gold highlight border left aligned */
    .assistant-bubble {
        background-color: #111A2E !important;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-left: 5px solid #F59E0B !important;
        border-radius: 16px 16px 16px 4px;
        padding: 16px 20px;
        margin: 4px auto 4px 0;
        width: fit-content;
        max-width: 88%;
        color: #E2E8F0 !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        animation: slideInLeft 0.25s ease;
    }

    @keyframes slideInRight {
        from { transform: translateX(15px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideInLeft {
        from { transform: translateX(-15px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }

    /* Status Pills */
    .status-badge {
        display: inline-flex;
        align-items: center;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.72rem;
        font-weight: 600;
    }
    
    .badge-ingested {
        background-color: rgba(52, 211, 153, 0.12);
        color: #34D399 !important;
        border: 1px solid rgba(52, 211, 153, 0.25);
    }
    
    .badge-pending {
        background-color: rgba(251, 191, 36, 0.12);
        color: #FBBF24 !important;
        border: 1px solid rgba(251, 191, 36, 0.25);
    }
    
    .badge-missing {
        background-color: rgba(248, 113, 113, 0.12);
        color: #F87171 !important;
        border: 1px solid rgba(248, 113, 113, 0.25);
    }
    
    .citation-pill {
        display: inline-block;
        background-color: rgba(96, 165, 250, 0.12);
        color: #93C5FD !important;
        border: 1px solid rgba(96, 165, 250, 0.25);
        border-radius: 6px;
        padding: 2px 8px;
        font-size: 0.72rem;
        font-weight: 500;
        margin-right: 6px;
        margin-top: 6px;
    }

    /* Sidebar Glassmorphic Box Cards */
    .sidebar-card {
        background: rgba(30, 41, 59, 0.5) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 12px;
    }
    
    /* Document preview explorer scrollable box */
    .explorer-box {
        background-color: #070B19 !important;
        border: 1px solid #1E293B !important;
        border-radius: 8px;
        padding: 12px;
        max-height: 250px;
        overflow-y: scroll;
        font-size: 0.85rem;
        line-height: 1.5;
        color: #94A3B8 !important;
        font-family: 'Outfit', sans-serif;
        white-space: pre-wrap;
    }

    /* Pulse dot styling */
    .pulse-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        background-color: #10B981;
        border-radius: 50%;
        margin-right: 8px;
        box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
        animation: pulse 1.8s infinite;
    }
    
    .pulse-dot-mock {
        background-color: #FBBF24;
        box-shadow: 0 0 0 0 rgba(251, 191, 36, 0.7);
    }
    
    @keyframes pulse {
        0% {
            transform: scale(0.95);
            box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
        }
        70% {
            transform: scale(1);
            box-shadow: 0 0 0 6px rgba(16, 185, 129, 0);
        }
        100% {
            transform: scale(0.95);
            box-shadow: 0 0 0 0 rgba(16, 185, 129, 0);
        }
    }

    /* --- SECTION F: VIEWPORT RESPONSIVENESS (MOBILE FRIENDLY) --- */
    @media screen and (max-width: 768px) {
        .hero-title {
            font-size: 2.1rem;
        }
        .hero-subtitle {
            font-size: 0.95rem;
        }
        .user-bubble {
            max-width: 92%;
            font-size: 0.88rem;
            padding: 12px 14px;
        }
        .assistant-bubble {
            max-width: 92%;
            font-size: 0.88rem;
            padding: 14px 16px;
        }
        .metric-flex-value {
            font-size: 1.3rem;
        }
        .metric-flex-label {
            font-size: 0.7rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# 3. Session State Core Initialization
if "chatbot" not in st.session_state:
    with st.spinner("Initializing CampusGuide AI Engine..."):
        st.session_state.chatbot = AdmissionChatbot()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

chatbot = st.session_state.chatbot
rag_manager = chatbot.rag_manager
granite_service = chatbot.granite_service

# Define target documents details
TARGET_DOCS = {
    "admission_brochure.pdf": "Admission Brochure",
    "fee_structure.pdf": "Fee Structure",
    "scholarship_information.pdf": "Scholarship Info",
    "hostel_information.pdf": "Hostel Accommodations",
    "academic_calendar.pdf": "Academic Calendar"
}

# 4. Sidebar: Settings, Override & Ingestion Panel
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; margin-top: 15px; margin-bottom: 25px;">
        <div style="font-size: 55px; filter: drop-shadow(0 4px 6px rgba(0,0,0,0.35));">🏛️</div>
        <h2 style="color: #FFFFFF !important; font-weight: 700; margin-top: 10px; margin-bottom: 2px; font-size: 1.3rem; letter-spacing: 0.5px;">CAMPUSGUIDE UNIVERSITY</h2>
        <span style="color: #64748B !important; font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 1.5px;">Admission Intelligence</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()

    # SECTION 1: Credentials Override Panel
    with st.expander("🔑 API Settings & Overrides", expanded=not granite_service.is_configured):
        st.markdown("<p style='font-size:0.75rem; color:#94A3B8 !important; margin-bottom:12px;'>Override credentials dynamically inside your active session:</p>", unsafe_allow_html=True)
        
        ui_api_key = st.text_input("IBM API Key", value=granite_service.api_key or "", type="password", key="ui_api_key")
        ui_project_id = st.text_input("watsonx Project ID", value=granite_service.project_id or "", key="ui_project_id")
        ui_model_id = st.text_input("Model ID", value=granite_service.model_id or "ibm/granite-4-h-small", key="ui_model_id")
        
        if st.button("Apply and Verify Connection", use_container_width=True):
            with st.spinner("Connecting to watsonx.ai..."):
                success, msg = granite_service.update_credentials(
                    api_key=ui_api_key,
                    project_id=ui_project_id,
                    model_id=ui_model_id
                )
                if success:
                    st.success(msg)
                else:
                    st.warning(msg)
                st.rerun()

    # SECTION 2: Connectivity Status Indicators
    st.markdown("### 🔌 System Connectivity")
    if granite_service.is_configured:
        st.markdown(f"""
        <div class="sidebar-card">
            <div style="display: flex; align-items: center; color: #34D399 !important; font-size: 0.88rem; font-weight: 600;">
                <span class="pulse-dot"></span>
                watsonx.ai Connected
            </div>
            <div style="color: #94A3B8 !important; font-size: 0.78rem; margin-top: 6px; margin-left: 16px;">
                Active Model: <code>{granite_service.model_id.split('/')[-1]}</code>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="sidebar-card">
            <div style="display: flex; align-items: center; color: #FBBF24 !important; font-size: 0.88rem; font-weight: 600;">
                <span class="pulse-dot pulse-dot-mock"></span>
                Running in Demo Mode
            </div>
            <div style="color: #94A3B8 !important; font-size: 0.78rem; margin-top: 6px; margin-left: 16px;">
                Mock engine enabled. Input keys above to connect live.
            </div>
        </div>
        """, unsafe_allow_html=True)

    # SECTION 3: Knowledge Base Document Tracker
    st.markdown("### 📚 Knowledge Base Index")
    
    ingested_files = rag_manager.get_ingested_pdfs()
    pdf_dir = rag_manager.PDF_DIR
    local_files = os.listdir(pdf_dir) if os.path.exists(pdf_dir) else []
    
    for filename, label in TARGET_DOCS.items():
        has_file = filename in local_files
        is_ingested = filename in ingested_files
        
        if is_ingested:
            badge = '<span class="status-badge badge-ingested">Ingested</span>'
        elif has_file:
            badge = '<span class="status-badge badge-pending">Ready</span>'
        else:
            badge = '<span class="status-badge badge-missing">Missing file</span>'
            
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; font-size: 0.82rem;">
            <span style="color: #CBD5E1 !important; font-weight: 500;">{label}</span>
            {badge}
        </div>
        """, unsafe_allow_html=True)

    # SECTION 4: Processing Actions
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("🔄 Ingest PDFs", use_container_width=True, help="Index files in pdfs/ into the database"):
            with st.spinner("Embedding chunks..."):
                success, msg = rag_manager.ingest_pdfs()
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
    with col_btn2:
        if st.button("🗑️ Reset DB", use_container_width=True, help="Purge ChromaDB index"):
            rag_manager.clear_vectorstore()
            st.success("purged index.")
            st.rerun()
            
    # Auto-generate mock data assistant
    if st.button("✨ Auto-Populate Mock PDFs", use_container_width=True, help="Generate brochures automatically"):
        with st.spinner("Writing PDFs and vectorizing..."):
            generate_all_pdfs(rag_manager.PDF_DIR)
            success, msg = rag_manager.ingest_pdfs()
            if success:
                st.success("Mock documents vectorized successfully!")
                st.rerun()
            else:
                st.error(msg)

    st.divider()
    
    # In-App Document Explorer Sidebar Previewer
    if ingested_files:
        st.markdown("### 📖 Document Text Explorer")
        selected_explorer_file = st.selectbox("Choose doc", ingested_files, label_visibility="collapsed")
        
        if selected_explorer_file:
            chunks = rag_manager.get_document_chunks(selected_explorer_file)
            if chunks:
                with st.expander(f"View {TARGET_DOCS.get(selected_explorer_file, selected_explorer_file)} Content", expanded=False):
                    st.markdown(f"**Total Segments**: {len(chunks)} chunks")
                    exp_text = ""
                    for chunk in chunks:
                        exp_text += f"[Page {chunk['page']}]\n{chunk['content']}\n\n"
                    st.markdown(f"<pre class='explorer-box'>{exp_text}</pre>", unsafe_allow_html=True)

    # Actions panel
    if st.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

# 5. Main Screen Layout & Aesthetics
st.markdown("""
<div class="hero-container">
    <h1 class="hero-title">CampusGuide AI</h1>
    <p class="hero-subtitle">AI-Powered College Admission Assistant</p>
</div>
<div class="glowing-divider"></div>
""", unsafe_allow_html=True)

# SECTION 5: Real-Time DB Metrics & Stats Cards
if ingested_files:
    total_docs = len(ingested_files)
    total_chunks = 0
    if rag_manager.vectorstore:
        try:
            db_get = rag_manager.vectorstore.get()
            if db_get and 'documents' in db_get:
                total_chunks = len(db_get['documents'])
        except:
            pass
            
    # Responsive Custom CSS Flex Metrics Layout
    st.markdown(f"""
    <div class="metrics-flex">
        <div class="metric-flex-item">
            <div class="metric-flex-value">🏛️ CG University</div>
            <div class="metric-flex-label">Counseling Authority</div>
        </div>
        <div class="metric-flex-item">
            <div class="metric-flex-value">{total_docs} / 5</div>
            <div class="metric-flex-label">Vectorized PDFs</div>
        </div>
        <div class="metric-flex-item">
            <div class="metric-flex-value">{total_chunks}</div>
            <div class="metric-flex-label">Knowledge Text Fragments</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# SECTION 6: Welcome Screen & FAQ chips
if not st.session_state.chat_history:
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.95)); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 12px; padding: 25px; margin-bottom: 25px;">
        <h3 style="color: #F59E0B !important; margin-top: 0; font-size: 1.3rem; font-weight: 700;">Welcome Student! 👋</h3>
        <p style="color: #E2E8F0 !important; font-size: 0.96rem; line-height: 1.6; margin-bottom: 15px;">
            I am your dedicated <strong>CampusGuide Advisor</strong>. I am trained using <strong>IBM Granite</strong> and 
            Retrieval-Augmented Generation to answer admissions queries regarding BCA/B.Tech eligibility, course fees, hostel accommodation, and scholarships.
        </p>
        <p style="color: #94A3B8 !important; font-size: 0.85rem; margin-bottom: 0;">
            🔒 <strong>Hallucination Guardrails:</strong> My replies are strictly restricted to the official documents inside our database. 
            If the answer cannot be found in the brochures, I will strictly respond: 
            <em>"I could not find this information in the admission documents."</em>
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    if not ingested_files:
        st.info("💡 **Developer Quickstart**: Vector database is empty. Click the golden **✨ Auto-Populate Mock PDFs** button in the sidebar to generate and load the mock brochure files instantly.")

    # Suggested Question Chips Block
    st.markdown("<p style='font-size: 0.9rem; font-weight: 600; color: #94A3B8 !important; margin-bottom:10px;'>💡 Click any popular counseling question below to ask instantly:</p>", unsafe_allow_html=True)
    
    faq_queries = [
        "What is the eligibility for BCA?",
        "What is the fee structure for B.Tech CSE?",
        "What scholarships are available?",
        "What is the hostel fee?",
        "What is the last date to apply?",
        "What documents are required for admission?"
    ]
    
    faq_cols = st.columns(3)
    for i, faq in enumerate(faq_queries):
        col_index = i % 3
        if faq_cols[col_index].button(faq, key=f"faq_{i}", use_container_width=True):
            st.session_state.chat_history.append({"role": "user", "content": faq})
            with st.spinner("Searching files & drafting response..."):
                response = chatbot.ask(faq)
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response["answer"],
                    "sources": response["sources"],
                    "timestamp": datetime.datetime.now().strftime("%I:%M %p")
                })
            st.rerun()

# SECTION 7: Chat History Rendering (Grounded Glassmorphism Bubbles)
for chat in st.session_state.chat_history:
    if chat["role"] == "user":
        st.markdown(f"""
        <div class="chat-container">
            <div style="text-align: right; font-size: 0.72rem; color: #64748B !important; margin-right: 8px; margin-bottom: 2px; font-weight: 500;">
                👤 Student
            </div>
            <div class="user-bubble">
                {chat["content"]}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Construct citations string
        citations_html = ""
        sources = chat.get("sources", [])
        if sources:
            citations_html = "<div style='margin-top: 10px; border-top: 1px solid rgba(255,255,255,0.06); padding-top: 8px;'>"
            citations_html += "<span style='font-size: 0.68rem; font-weight: 700; color: #64748B !important; text-transform: uppercase; display: block; margin-bottom: 4px;'>Sources Cited:</span>"
            for src in sources:
                citations_html += f'<span class="citation-pill">📄 {src}</span>'
            citations_html += "</div>"
            
        time_str = chat.get("timestamp", "")
        time_html = f"<span style='font-size: 0.68rem; color:#475569; margin-left: 8px;'>({time_str})</span>" if time_str else ""
        
        st.markdown(f"""
        <div class="chat-container">
            <div style="text-align: left; font-size: 0.72rem; color: #F59E0B !important; margin-left: 8px; margin-bottom: 2px; font-weight: 600;">
                🎓 CampusGuide Advisor {time_html}
            </div>
            <div class="assistant-bubble">
                <div style="line-height: 1.5;">{chat["content"]}</div>
                {citations_html}
            </div>
        </div>
        """, unsafe_allow_html=True)

# Chat Input Block
if prompt_query := st.chat_input("Type your admission questions here..."):
    st.session_state.chat_history.append({"role": "user", "content": prompt_query})
    st.rerun()

# Run generation if user query is registered last
if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
    user_query = st.session_state.chat_history[-1]["content"]
    
    with st.chat_message("assistant", avatar="🎓"):
        with st.spinner("Consulting vector index & generating response..."):
            response = chatbot.ask(user_query)
            
        # Append answer to conversation history
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response["answer"],
            "sources": response["sources"],
            "timestamp": datetime.datetime.now().strftime("%I:%M %p")
        })
        st.rerun()

# SECTION 8: Export Transcript Feature
if st.session_state.chat_history:
    st.markdown(" ")
    # Compile history to markdown
    transcript_md = f"# CampusGuide AI - Admission Counseling Transcript\n"
    transcript_md += f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    transcript_md += f"System Status: {'Live Model (IBM Granite)' if granite_service.is_configured else 'Offline Demo Mode'}\n"
    transcript_md += f"Model ID: {granite_service.model_id}\n\n"
    transcript_md += "---\n\n"
    
    for msg in st.session_state.chat_history:
        role = "Student" if msg["role"] == "user" else "Advisor"
        time_tag = f" ({msg['timestamp']})" if msg.get('timestamp') else ""
        transcript_md += f"### 💬 {role}{time_tag}:\n"
        transcript_md += f"{msg['content']}\n\n"
        if msg.get("sources"):
            transcript_md += f"*Sources Utilized*: {', '.join(msg['sources'])}\n\n"
        transcript_md += "---\n\n"
        
    st.download_button(
        label="📥 Download Chat Counseling Transcript (Markdown)",
        data=transcript_md,
        file_name=f"CampusGuide_Transcript_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
        mime="text/markdown",
        use_container_width=True
    )
