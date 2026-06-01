import streamlit as st
from modeltrain import ask_question, ingest_url, ingest_pdf, ingest_text_file

st.set_page_config(
    page_title="RAG Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] { font-family: 'Sora', sans-serif !important; }

    .stApp {
        background: #0d0f14;
        background-image:
            radial-gradient(ellipse 80% 50% at 50% -10%, rgba(99,102,241,0.18) 0%, transparent 65%),
            radial-gradient(ellipse 40% 30% at 85% 80%, rgba(20,184,166,0.10) 0%, transparent 55%);
    }

    #MainMenu, footer, header { visibility: hidden; }
    .block-container {
        padding-top: 3rem !important;
        padding-bottom: 3rem !important;
        max-width: 720px !important;
    }

    /* ── Hero ── */
    .hero { text-align: center; margin-bottom: 2.4rem; }
    .hero-badge {
        display: inline-flex; align-items: center; gap: 6px;
        background: rgba(99,102,241,0.12);
        border: 1px solid rgba(99,102,241,0.30);
        border-radius: 100px; padding: 5px 14px;
        font-size: 11px; font-weight: 500; color: #a5b4fc;
        letter-spacing: 0.07em; text-transform: uppercase; margin-bottom: 1rem;
    }
    .hero-badge .dot {
        width: 6px; height: 6px; border-radius: 50%;
        background: #6366f1; box-shadow: 0 0 6px #6366f1;
        animation: blink 2s infinite;
    }
    @keyframes blink { 0%,100%{opacity:1} 50%{opacity:.35} }
    .hero h1 {
        font-size: 2.5rem !important; font-weight: 600 !important;
        color: #f1f5f9 !important; letter-spacing: -0.03em;
        line-height: 1.15 !important; margin: 0 0 .55rem !important;
    }
    .hero h1 span { color: #818cf8; }
    .hero p { font-size: .95rem; color: #64748b; margin: 0; font-weight: 300; }

    hr { border-color: rgba(255,255,255,0.07) !important; margin: 1rem 0 !important; }

    [data-testid="stChatMessageAvatarUser"],
    [data-testid="stChatMessageAvatarAssistant"] {
        border-radius: 50% !important;
        width: 36px !important; height: 36px !important;
        display: flex !important; align-items: center !important;
        justify-content: center !important;
        font-size: 15px !important; font-weight: 600 !important;
        flex-shrink: 0 !important;
    }
    [data-testid="stChatMessageAvatarUser"] {
        background: linear-gradient(135deg,#4f46e5,#818cf8) !important;
        color: #fff !important;
    }
    [data-testid="stChatMessageAvatarAssistant"] {
        background: rgba(20,184,166,.15) !important;
        border: 1px solid rgba(20,184,166,.35) !important;
        color: #2dd4bf !important;
    }
    [data-testid="stChatMessage"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        gap: 10px !important;
        align-items: flex-start !important;
    }
    [data-testid="stChatMessageContent"] {
        border-radius: 14px !important;
        padding: 11px 15px !important;
        font-size: .925rem !important;
        line-height: 1.65 !important;
        max-width: 82% !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"])
        [data-testid="stChatMessageContent"] {
        background: rgba(255,255,255,0.045) !important;
        border: 1px solid rgba(255,255,255,0.09) !important;
        color: #cbd5e1 !important;
        border-bottom-left-radius: 4px !important;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"])
        [data-testid="stChatMessageContent"] {
        background: linear-gradient(135deg,#4f46e5,#6366f1) !important;
        border: none !important;
        color: #e0e7ff !important;
        border-bottom-right-radius: 4px !important;
    }
    [data-testid="stChatMessageContent"] p,
    [data-testid="stChatMessageContent"] * {
        color: inherit !important;
        font-family: 'Sora', sans-serif !important;
        margin: 0 !important;
    }

    /* ── Source pills ── */
    .source-row {
        display: flex; flex-wrap: wrap; gap: 5px;
        margin: 6px 0 10px 46px;
    }
    .source-pill {
        display: inline-flex; align-items: center; gap: 5px;
        background: rgba(99,102,241,0.09);
        border: 1px solid rgba(99,102,241,0.22);
        border-radius: 100px; padding: 3px 10px;
        font-size: 11.5px; color: #a5b4fc;
        font-family: 'JetBrains Mono', monospace;
    }
    .source-pill::before {
        content: ''; width: 5px; height: 5px;
        border-radius: 50%; background: #6366f1; display: inline-block;
    }

    /* ── Chat input ── */
    [data-testid="stChatInput"] {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(255,255,255,0.11) !important;
        border-radius: 14px !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: rgba(99,102,241,0.55) !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,0.11) !important;
    }
    [data-testid="stChatInput"] textarea {
        background: transparent !important;
        color: #f1f5f9 !important;
        font-family: 'Sora', sans-serif !important;
        font-size: .95rem !important;
        caret-color: #818cf8 !important;
    }
    [data-testid="stChatInput"] textarea::placeholder { color: #475569 !important; }
    [data-testid="stChatInput"] button {
        background: linear-gradient(135deg,#4f46e5,#6366f1) !important;
        border: none !important; border-radius: 9px !important;
        color: #fff !important;
    }
    [data-testid="stChatInput"] button:hover { opacity: .85 !important; }

    /* ── Sidebar styling ── */
    [data-testid="stSidebar"] {
        background: #0d0f14 !important;
        border-right: 1px solid rgba(255,255,255,0.07) !important;
    }
    [data-testid="stSidebar"] * { color: #cbd5e1 !important; }
    [data-testid="stSidebar"] .stButton button {
        background: linear-gradient(135deg,#4f46e5,#6366f1) !important;
        color: #fff !important; border: none !important;
        border-radius: 10px !important; font-family: 'Sora', sans-serif !important;
        font-weight: 500 !important;
    }
    [data-testid="stSidebar"] .stButton button:hover { opacity: .85 !important; }
    [data-testid="stSidebar"] .stTextInput input,
    [data-testid="stSidebar"] .stSelectbox select {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        color: #f1f5f9 !important; border-radius: 8px !important;
    }
    .indexed-source {
        background: rgba(99,102,241,0.08);
        border: 1px solid rgba(99,102,241,0.20);
        border-radius: 8px; padding: 6px 10px;
        font-size: 11.5px; color: #a5b4fc !important;
        font-family: 'JetBrains Mono', monospace;
        margin-bottom: 4px; word-break: break-all;
    }

    /* ── Status bar ── */
    .status-bar {
        display: flex; align-items: center; justify-content: center;
        gap: 7px; font-size: 11.5px; color: #334155; margin-top: 1.2rem;
    }
    .status-dot {
        width: 6px; height: 6px; border-radius: 50%;
        background: #10b981; box-shadow: 0 0 5px #10b981;
    }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "sources" not in st.session_state:
    st.session_state.sources = []
if "doc_count" not in st.session_state:
    st.session_state.doc_count = 0

# ── Sidebar: Knowledge Base Manager ──────────────────────────────────────
with st.sidebar:
    st.markdown("### 📚 Knowledge Base")
    st.markdown("---")

    source_type = st.radio(
        "Choose Source Type",
        ["🌐 Website URL", "📄 PDF", "📝 TXT / MD"],
        label_visibility="collapsed"
    )

    # ── Website URL ───────────────────────────────────────────────────
    if source_type == "🌐 Website URL":
        st.markdown("**🌐 Add a Website**")
        url_input = st.text_input(
            "Enter URL",
            placeholder="https://example.com",
            label_visibility="collapsed"
        )
        if st.button("⬆ Ingest URL", use_container_width=True):
            if url_input.strip():
                with st.spinner("Scraping and indexing…"):
                    try:
                        count = ingest_url(url_input.strip())
                        st.session_state.sources.append(url_input.strip())
                        st.session_state.doc_count += count
                        st.success(f"✅ {count} chunks indexed!")
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
            else:
                st.warning("⚠️ Please enter a URL.")

    # ── PDF Upload ────────────────────────────────────────────────────
    elif source_type == "📄 PDF":
        st.markdown("**📄 Upload PDF Files**")
        pdf_files = st.file_uploader(
            "Upload PDFs",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )
        if st.button("⬆ Ingest PDFs", use_container_width=True):
            if pdf_files:
                for f in pdf_files:
                    with st.spinner(f"Indexing {f.name}…"):
                        try:
                            count = ingest_pdf(f.read(), f.name)
                            st.session_state.sources.append(f.name)
                            st.session_state.doc_count += count
                            st.success(f"✅ {f.name} → {count} chunks")
                        except Exception as e:
                            st.error(f"❌ {f.name}: {e}")
            else:
                st.warning("⚠️ Please upload at least one PDF.")

    # ── TXT / MD Upload ───────────────────────────────────────────────
    elif source_type == "📝 TXT / MD":
        st.markdown("**📝 Upload Text Files**")
        txt_files = st.file_uploader(
            "Upload TXT or MD files",
            type=["txt", "md"],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )
        if st.button("⬆ Ingest Files", use_container_width=True):
            if txt_files:
                for f in txt_files:
                    with st.spinner(f"Indexing {f.name}…"):
                        try:
                            count = ingest_text_file(f.read(), f.name)
                            st.session_state.sources.append(f.name)
                            st.session_state.doc_count += count
                            st.success(f"✅ {f.name} → {count} chunks")
                        except Exception as e:
                            st.error(f"❌ {f.name}: {e}")
            else:
                st.warning("⚠️ Please upload at least one file.")

    # ── Indexed Sources List ──────────────────────────────────────────
    if st.session_state.sources:
        st.markdown("---")
        st.markdown(f"**✅ Indexed Sources ({len(st.session_state.sources)})**")
        for src in st.session_state.sources:
            # Shorten long URLs/filenames for display
            label = src if len(src) <= 40 else src[:37] + "…"
            st.markdown(f'<div class="indexed-source">📎 {label}</div>', unsafe_allow_html=True)

        # Clear knowledge base button
        st.markdown("")
        if st.button("🗑 Clear All Sources", use_container_width=True):
            st.session_state.sources = []
            st.session_state.doc_count = 0
            st.session_state.messages = []
            import shutil, os
            if os.path.exists("faiss_db"):
                shutil.rmtree("faiss_db")
            # Reset in-memory vectorstore
            import modeltrain
            modeltrain.vectorstore = None
            st.success("🗑 Knowledge base cleared!")
            st.rerun()

# ── Hero header ───────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge"><span class="dot"></span>RAG · Powered by Groq</div>
    <h1>Ask Your <span>Documents</span></h1>
    <p>Upload PDFs, text files, or add a website URL — then chat with your data.</p>
</div>
""", unsafe_allow_html=True)

# ── Render chat history ───────────────────────────────────────────────────
for msg in st.session_state.messages:
    role = msg["role"]
    avatar = "🧑" if role == "user" else "🤖"
    with st.chat_message(role, avatar=avatar):
        st.markdown(msg["content"], unsafe_allow_html=True)
    if role == "assistant" and msg.get("sources"):
        pills = "".join(
            f'<span class="source-pill">{s}</span>' for s in msg["sources"]
        )
        st.markdown(f'<div class="source-row">{pills}</div>', unsafe_allow_html=True)

# ── Chat input ────────────────────────────────────────────────────────────
if question := st.chat_input("Ask a question about your documents…"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Searching knowledge base…"):
            answer = ask_question(question)
        st.markdown(answer, unsafe_allow_html=True)

    # Surface the sources used for this answer
    answer_sources = st.session_state.sources[-3:] if st.session_state.sources else []
    if answer_sources:
        pills = "".join(f'<span class="source-pill">{s}</span>' for s in answer_sources)
       

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": answer_sources
    })

# ── Status bar ────────────────────────────────────────────────────────────
doc_count = st.session_state.doc_count
status_text = f"{doc_count} chunks indexed" if doc_count > 0 else "No documents indexed yet"
st.markdown(f"""
<div class="status-bar">
    <span class="status-dot"></span>
    Knowledge base connected &nbsp;·&nbsp; {status_text}
</div>
""", unsafe_allow_html=True)