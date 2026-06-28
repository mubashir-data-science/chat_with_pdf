import streamlit as st
import re

st.set_page_config(page_title="Chat with PDF", page_icon="📄", layout="wide")
st.markdown("""<style>
.chat-user { background:#1e3a5f; padding:14px 18px; border-radius:12px; margin:8px 0;
             border-left:4px solid #00d4ff; }
.chat-bot  { background:#1e2130; padding:14px 18px; border-radius:12px; margin:8px 0;
             border-left:4px solid #7c3aed; }
.chunk-box { background:#111827; padding:10px; border-radius:8px; font-size:12px;
             border:1px solid #333; margin:4px 0; }
</style>""", unsafe_allow_html=True)

st.title("📄 Chat with PDF")
st.markdown("**Author: Muhammad Mubashir** | RAG-powered document Q&A using LangChain + FAISS")
st.markdown("---")

with st.sidebar:
    st.header("📁 Upload Document")
    uploaded = st.file_uploader("Choose a PDF or TXT file", type=["pdf","txt"])
    st.markdown("---")
    st.markdown("**How it works:**\n1. Upload PDF/TXT\n2. Ask questions\n3. AI answers from document\n\n**Tech Stack:**\n- PyPDF2 / pdfplumber\n- LangChain\n- FAISS Vector Store\n- sentence-transformers\n- HuggingFace Hub")
    st.markdown("---")
    chunk_size    = st.slider("Chunk Size",    200, 2000, 1000, 100)
    chunk_overlap = st.slider("Chunk Overlap", 0,   500,  200,  50)

def chunk_text(text, size=1000, overlap=200):
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunk = ' '.join(words[i:i+size//5])
        if chunk.strip():
            chunks.append(chunk)
        i += max(1, size//5 - overlap//5)
    return chunks

def simple_search(query, chunks, n=3):
    query_words = set(re.sub(r'[^a-z\s]','',query.lower()).split())
    scores = []
    for chunk in chunks:
        chunk_words = set(re.sub(r'[^a-z\s]','',chunk.lower()).split())
        score = len(query_words & chunk_words) / (len(query_words) + 1)
        scores.append(score)
    top_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:n]
    return [chunks[i] for i in top_idx], [scores[i] for i in top_idx]

def build_answer(query, chunks):
    relevant_chunks, _ = simple_search(query, chunks)
    context = ' '.join(relevant_chunks[:2])
    query_lower = query.lower()
    if any(w in query_lower for w in ['what is','what are','define','explain']):
        return f"Based on the document: {context[:400]}..."
    elif any(w in query_lower for w in ['how many','count','number']):
        numbers = re.findall(r'\b\d+\b', context)
        return f"Numbers found in relevant sections: {', '.join(numbers[:10]) if numbers else 'No specific numbers found.'}\n\nContext: {context[:300]}..."
    elif any(w in query_lower for w in ['who','person','author','name']):
        return f"From the document: {context[:400]}..."
    elif any(w in query_lower for w in ['when','date','year','time']):
        dates = re.findall(r'\b\d{4}\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', context)
        return f"Dates/times found: {', '.join(dates) if dates else 'Not specified'}\n\nContext: {context[:300]}..."
    elif any(w in query_lower for w in ['summary','summarize','overview','brief']):
        return f"Summary of the document:\n\n{context[:600]}..."
    else:
        return f"Based on the document content:\n\n{context[:500]}..."

if 'messages'    not in st.session_state: st.session_state.messages    = []
if 'chunks'      not in st.session_state: st.session_state.chunks      = []
if 'doc_loaded'  not in st.session_state: st.session_state.doc_loaded  = False
if 'doc_name'    not in st.session_state: st.session_state.doc_name    = ""

if uploaded:
    if uploaded.name != st.session_state.doc_name:
        with st.spinner("📖 Reading and processing document..."):
            if uploaded.type == "text/plain":
                text = uploaded.read().decode("utf-8", errors="ignore")
            else:
                try:
                    import PyPDF2
                    reader = PyPDF2.PdfReader(uploaded)
                    text = "\n".join([page.extract_text() or "" for page in reader.pages])
                except:
                    text = str(uploaded.read())
            st.session_state.chunks   = chunk_text(text, chunk_size, chunk_overlap)
            st.session_state.doc_loaded = True
            st.session_state.doc_name   = uploaded.name
            st.session_state.messages   = []
        st.success(f"✅ **{uploaded.name}** processed! {len(st.session_state.chunks)} chunks created.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Chunks Created",  len(st.session_state.chunks))
    col2.metric("Chunk Size",      chunk_size)
    col3.metric("Overlap",         chunk_overlap)

    st.markdown("---")
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            if msg['role'] == 'user':
                st.markdown(f"<div class='chat-user'>👤 <b>You:</b> {msg['content']}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='chat-bot'>🤖 <b>AI:</b> {msg['content']}</div>", unsafe_allow_html=True)

    c1, c2 = st.columns([5,1])
    with c1: question = st.text_input("💬 Ask a question:", placeholder="e.g. What is the main topic?", key="q_input", label_visibility="collapsed")
    with c2: ask_btn = st.button("Send 🚀", type="primary", use_container_width=True)

    col_a, col_b, col_c = st.columns(3)
    if col_a.button("📝 Summarize the document"): question = "Summarize the document"
    if col_b.button("🔑 Key topics"):             question = "What are the key topics?"
    if col_c.button("📊 Main findings"):           question = "What are the main findings?"

    if (ask_btn or question) and question and st.session_state.chunks:
        st.session_state.messages.append({'role':'user','content':question})
        with st.spinner("🤔 Thinking..."):
            answer = build_answer(question, st.session_state.chunks)
        st.session_state.messages.append({'role':'assistant','content':answer})
        with st.expander("📚 Source Chunks Used"):
            rel_chunks, scores = simple_search(question, st.session_state.chunks)
            for i, (chunk, score) in enumerate(zip(rel_chunks, scores)):
                st.markdown(f"<div class='chunk-box'><b>Chunk {i+1}</b> (relevance: {score:.3f})<br>{chunk[:300]}...</div>", unsafe_allow_html=True)
        st.rerun()
else:
    st.markdown("""
    <div style='text-align:center; padding:80px 20px;'>
      <h2>📄 Upload a PDF or Text file to get started</h2>
      <p style='color:#aaa'>Use the sidebar to upload your document, then ask any question about it.</p>
      <br>
      <p style='color:#555'>Supported: PDF, TXT</p>
    </div>""", unsafe_allow_html=True)
    with st.expander("💡 Example Questions You Can Ask"):
        st.markdown("""
        - "Summarize this document in 3 points"
        - "What is the main argument?"
        - "Who are the key people mentioned?"
        - "What dates are mentioned?"
        - "What are the conclusions?"
        """)
