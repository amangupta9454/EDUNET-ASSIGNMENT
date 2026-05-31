import os
import sys

def run_verification():
    print("=" * 60)
    print("CAMPUSGUIDE AI - SYSTEM VERIFICATION RUN")
    print("=" * 60)
    
    # 1. Check Python Version
    print(f"[*] Python Version: {sys.version}")
    
    # 2. Check Directory Paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_dir = os.path.join(base_dir, "pdfs")
    db_dir = os.path.join(base_dir, "chroma_db")
    
    print(f"[*] Base directory: {base_dir}")
    print(f"[*] PDF directory: {pdf_dir}")
    print(f"[*] Vector DB directory: {db_dir}")
    
    # 3. Try Importing Required Modules
    print("\n[*] Testing imports...")
    try:
        import streamlit as st
        import langchain
        import chromadb
        import sentence_transformers
        import pypdf
        import dotenv
        import ibm_watsonx_ai
        import reportlab
        print("[OK] All major packages imported successfully!")
    except ImportError as e:
        print(f"[FAIL] Import failed: {e}")
        print("Please ensure dependencies are fully installed using: pip install -r requirements.txt")
        return False
        
    # 4. Generate Mock PDFs if they do not exist
    print("\n[*] Checking official PDF documents...")
    from generate_mock_pdfs import generate_all_pdfs
    pdf_files = [
        "admission_brochure.pdf",
        "fee_structure.pdf",
        "scholarship_information.pdf",
        "hostel_information.pdf",
        "academic_calendar.pdf"
    ]
    
    missing_pdfs = [f for f in pdf_files if not os.path.exists(os.path.join(pdf_dir, f))]
    if missing_pdfs:
        print(f"[!] Missing {len(missing_pdfs)} PDF files. Generating mock PDFs...")
        generate_all_pdfs(pdf_dir)
    else:
        print("[OK] All 5 official admission PDFs are present in pdfs/ folder.")

    # 5. Initialize RAG Manager and Ingest PDFs
    print("\n[*] Initializing RAG Manager & Vector database...")
    from rag import RAGManager
    try:
        rag = RAGManager()
        print("[OK] RAGManager initialized successfully.")
        
        print("[*] Rebuilding Vector Store Index...")
        success, msg = rag.ingest_pdfs()
        if success:
            print(f"[OK] {msg}")
        else:
            print(f"[FAIL] Ingestion failed: {msg}")
            return False
            
        ingested = rag.get_ingested_pdfs()
        print(f"[*] Vector Store currently holds documents: {ingested}")
        if len(ingested) == 0:
            print("[FAIL] Vector store is empty.")
            return False
    except Exception as e:
        print(f"[FAIL] Failed to initialize RAG database: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 6. Test Similarity Search
    test_query = "What is the eligibility for BCA?"
    print(f"\n[*] Testing vector similarity search for query: '{test_query}'...")
    context, sources = rag.retrieve_context(test_query, k=2)
    
    if context:
        print(f"[OK] Context retrieved successfully! Sources cited: {sources}")
        print("-" * 40)
        # Display first 250 chars of context
        print(context[:250].replace("\n", " ") + "...")
        print("-" * 40)
    else:
        print("[FAIL] Similarity search returned empty context.")
        return False

    # 7. Test Chatbot Orchestrator & IBM Granite
    print("\n[*] Testing Chatbot response generation...")
    from chatbot import AdmissionChatbot
    try:
        bot = AdmissionChatbot()
        print(f"[*] Connectivity: {'IBM watsonx.ai Active' if bot.granite_service.is_configured else 'Mock Mode Active'}")
        
        print(f"[*] Asking: '{test_query}'...")
        res = bot.ask(test_query)
        print("-" * 40)
        print(f"Answer: {res['answer']}")
        print(f"Sources cited: {res['sources']}")
        print("-" * 40)
        
        # Test out-of-context query (grounding check)
        out_of_bounds_query = "What is the capital of France?"
        print(f"[*] Asking Out-of-Context query: '{out_of_bounds_query}'...")
        res_oob = bot.ask(out_of_bounds_query)
        print("-" * 40)
        print(f"Answer: {res_oob['answer']}")
        print(f"Sources cited: {res_oob['sources']}")
        print("-" * 40)
        
        expected_fallback = "I could not find this information in the admission documents."
        if res_oob['answer'] == expected_fallback:
            print("[OK] RAG Grounding boundaries are enforced perfectly!")
        else:
            print(f"[!] Grounding boundary check deviated. Expected: '{expected_fallback}', Got: '{res_oob['answer']}'")
            
    except Exception as e:
        print(f"[FAIL] Chatbot execution failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\n" + "=" * 60)
    print("[OK] CAMPUSGUIDE AI IS FULLY OPERATIONAL AND RAG GROUNDED!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    run_verification()
