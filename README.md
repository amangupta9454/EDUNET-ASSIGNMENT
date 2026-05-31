# CampusGuide AI – College Admission Assistant 🎓

CampusGuide AI is a professional, AI-powered Retrieval-Augmented Generation (RAG) admission chatbot designed to answer student admission inquiries using official college documents. 

The application utilizes **IBM Granite Instruct** via IBM watsonx.ai for text generation and uses a local **ChromaDB** vector database populated by document chunks embedded with **Sentence Transformers** (Hugging Face `all-MiniLM-L6-v2`).

---

## 🏛️ Application Architecture

```
User Query ➔ Similarity Search (ChromaDB) ➔ Context Retreival ➔ Prompt Assembly ➔ IBM Granite Instruct (watsonx.ai) ➔ Grounded Answer
```

1. **Document Loading**: Text is parsed from PDF documents stored inside the `pdfs/` folder.
2. **Text Chunking**: Documents are split using LangChain's `RecursiveCharacterTextSplitter` into overlapping chunks of 1000 characters.
3. **Embeddings & Storage**: High-quality vector embeddings are generated locally via `sentence-transformers` and indexed within a persistent `ChromaDB` vector store.
4. **Retrieval Search**: User queries trigger semantic similarity checks across the database to retrieve relevant text paragraphs.
5. **Grounded Generation**: IBM Granite synthesizes a precise response strictly constrained by the retrieved context. If the information is not found, the chatbot strictly responds with: *"I could not find this information in the admission documents."*
6. **Sources & Citations**: Contributing files are extracted and displayed underneath each answer.

---

## 📁 Project Structure

```
campusguide-ai/
├── app.py                  # Main Streamlit Frontend Portal
├── chatbot.py              # Chat Orchestration & Grounded Fallback Processing
├── rag.py                  # Chunking, Embedding, Vector Store Core Operations
├── granite_service.py      # IBM watsonx.ai Connection Service & Demo Fallback
├── generate_mock_pdfs.py   # Quickstart PDF Document Builder
├── requirements.txt        # Package dependencies list
├── .env                    # Active local credentials (ignored by git)
├── .env.example            # Environment configuration template
├── pdfs/                   # Folder for storing official admission PDFs
└── chroma_db/              # Directory for persistent ChromaDB storage
```

---

## ⚡ Quickstart Setup Guide

Follow these simple steps to run the application on your local machine:

### 1. Clone or Open the Directory
Open your terminal and navigate to the project directory:
```bash
cd campusguide-ai
```

### 2. Create and Activate a Virtual Environment
Create a clean isolated environment using Python 3.12:

**On Windows (Command Prompt or PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
```

**On macOS or Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install All Dependencies
Install the required packages listed in the requirements file:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
1. Copy the environment template file:
   ```bash
   cp .env.example .env
   ```
2. Open the new `.env` file in your favorite text editor and fill in your IBM watsonx.ai credentials:
   ```env
   IBM_API_KEY=your_actual_ibm_api_key_here
   PROJECT_ID=your_actual_watsonx_project_id_here
   IBM_URL=https://us-south.ml.cloud.ibm.com
   GRANITE_MODEL_ID=ibm/granite-3-8b-instruct
   ```
   *Note: If you do not have IBM watsonx.ai credentials yet, the application will automatically run in **Demo/Mock Mode** using the retrieved context to draft responses! This allows you to test the full system out-of-the-box instantly.*

### 5. Add PDFs & Ingest the Knowledge Base
To populate the chatbot's knowledge, you have two options:
* **Option A (Instant Quickstart)**: Launch the app, and click the golden **✨ Auto-Generate & Ingest Mock PDFs** button in the sidebar. This will instantly programmatically generate 5 rich, valid PDFs (brochures, fees, accommodations, calendars) inside the `pdfs/` folder and vectorize them.
* **Option B (Personal Documents)**: Manually place your own college admission PDFs (e.g. `admission_brochure.pdf`, `fee_structure.pdf`) inside the `pdfs/` folder. Then, click **🔄 Ingest PDFs** in the sidebar.

### 6. Run the Application
Start the Streamlit application local server:
```bash
streamlit run app.py
```
This will automatically open the dashboard interface in a new browser tab (usually at `http://localhost:8501`).

---

## 💬 Sample Inquiries to Try

Here are some standard admission queries handled by the system:
* *What is the eligibility for BCA?*
* *What documents are required for admission?*
* *What is the fee structure for B.Tech CSE?*
* *What scholarships are available?*
* *What is the hostel fee?*
* *What is the last date to apply?*
* *What is the capital of France?* (Tests the grounded safety constraint; should trigger: *"I could not find this information in the admission documents."*)

---

## 🔒 Grounded RAG Safety Policy
To prevent AI hallucinations, the chatbot relies on hard-coded boundaries:
* It forces the IBM Granite model to answer **only** from the context.
* If semantic context score is empty or if Granite returns keywords indicating lack of information, the orchestrator overrides the response to the official fallback statement:
  > *"I could not find this information in the admission documents."*
* Sources are tracked per paragraph block and cited accurately.
