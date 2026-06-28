# 📄 Chat with PDF using RAG + LangChain

Upload any PDF and ask questions in natural language. Built with LangChain, FAISS vector store, and HuggingFace embeddings.

![Python](https://img.shields.io/badge/Python-3.10-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red?style=flat-square&logo=streamlit)
![LangChain](https://img.shields.io/badge/LangChain-RAG-green?style=flat-square)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Embeddings-yellow?style=flat-square)

## 🚀 Run the App
```bash
git clone https://github.com/Mohammadmubashir123/chat-with-pdf.git
cd chat-with-pdf
pip install -r requirements.txt
streamlit run app.py
```

## 🧠 How It Works
```
PDF Upload → Text Extraction → Chunking → Embeddings → FAISS → Similarity Search → Answer
```

## 📂 Structure
```
chat-with-pdf/
├── app.py              ← Streamlit web app
├── requirements.txt
└── README.md
```
*Built by Muhammad Mubashir*
