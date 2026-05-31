import os
import shutil
import logging
from dotenv import load_dotenv

# Import langchain components
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RAG_Service")

# Define base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.join(BASE_DIR, "pdfs")
DB_DIR = os.path.join(BASE_DIR, "chroma_db")

# Ensure base directories exist
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(DB_DIR, exist_ok=True)

class RAGManager:
    def __init__(self):
        """
        Initializes the RAG Manager by setting up Sentence Transformers 
        and establishing the Chroma Vector Database connection.
        """
        load_dotenv()
        # Initialize Sentence Transformers model for local vector embeddings
        logger.info("Initializing HuggingFace Sentence-Transformers embeddings...")
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vectorstore = None
        self.PDF_DIR = PDF_DIR
        self.DB_DIR = DB_DIR
        self._init_vectorstore()

    def _init_vectorstore(self):
        """Initializes connection to persistent Chroma DB."""
        try:
            # Only connect if the directory contains database files
            if os.path.exists(DB_DIR) and len(os.listdir(DB_DIR)) > 0:
                self.vectorstore = Chroma(
                    persist_directory=DB_DIR,
                    embedding_function=self.embeddings
                )
                logger.info("Chroma vector store loaded successfully from disk.")
            else:
                self.vectorstore = None
                logger.info("Chroma database is currently empty or uninitialized.")
        except Exception as e:
            logger.error(f"Error loading Chroma DB: {e}")
            self.vectorstore = None

    def get_ingested_pdfs(self) -> list:
        """
        Retrieves a sorted list of unique PDF file basenames currently loaded in the database index.
        """
        if not self.vectorstore:
            self._init_vectorstore()
            if not self.vectorstore:
                return []
        try:
            db_data = self.vectorstore.get()
            if not db_data or 'metadatas' not in db_data or not db_data['metadatas']:
                return []
                
            unique_sources = set()
            for metadata in db_data['metadatas']:
                if metadata and 'source' in metadata:
                    basename = os.path.basename(metadata['source'])
                    unique_sources.add(basename)
            return sorted(list(unique_sources))
        except Exception as e:
            logger.error(f"Failed to fetch ingested document sources: {e}")
            return []

    def ingest_pdfs(self) -> tuple:
        """
        Loads all PDFs from the pdfs/ folder, splits them into logical chunks,
        creates vector embeddings, and saves them to the Chroma vector store.
        Returns:
            (success_status: bool, message: str)
        """
        if not os.path.exists(PDF_DIR):
            os.makedirs(PDF_DIR, exist_ok=True)
            return False, "Created the 'pdfs/' directory. Please place your official college PDFs inside it."

        pdf_files = [f for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")]
        if not pdf_files:
            return False, "No PDF documents found in the 'pdfs/' directory. Please add admission PDFs to proceed."

        try:
            logger.info(f"Ingesting PDFs from '{PDF_DIR}'...")
            
            # Load PDF files from directory using langchain PyPDFLoader wrapped in PyPDFDirectoryLoader
            loader = PyPDFDirectoryLoader(PDF_DIR)
            documents = loader.load()
            if not documents:
                return False, "Could not extract text from the PDF files. Please ensure they contain readable text."

            # Text Splitting
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200,
                length_function=len
            )
            chunks = text_splitter.split_documents(documents)
            logger.info(f"Loaded {len(documents)} pages, split into {len(chunks)} text chunks.")

            # Recreate DB directory fresh to avoid index pollution/duplications
            self.clear_vectorstore()

            # Load into Chroma DB and generate vector embeddings
            self.vectorstore = Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory=DB_DIR
            )
            
            # Save vectors to disk
            try:
                self.vectorstore.persist()
            except AttributeError:
                pass  # Persists automatically in newer LangChain/Chroma setups

            logger.info("Chroma vector database has been successfully built.")
            return True, f"Ingested {len(pdf_files)} PDF(s) successfully, generated {len(chunks)} indexable text chunks."
            
        except Exception as e:
            logger.error(f"Error during document ingestion: {e}")
            return False, f"Ingestion error: {str(e)}"

    def retrieve_context(self, question: str, k: int = 4) -> tuple:
        """
        Queries the vector store for context chunks closest to the question vector.
        Returns:
            (context_text: str, source_citations: list)
        """
        if not self.vectorstore:
            self._init_vectorstore()
            if not self.vectorstore:
                return "", []

        try:
            # Query the database
            results = self.vectorstore.similarity_search(question, k=k)
            if not results:
                return "", []

            context_chunks = []
            sources = []
            
            for doc in results:
                context_chunks.append(doc.page_content)
                source_path = doc.metadata.get("source", "Unknown")
                source_name = os.path.basename(source_path)
                if source_name not in sources:
                    sources.append(source_name)

            combined_context = "\n\n---\n\n".join(context_chunks)
            return combined_context, sources
        except Exception as e:
            logger.error(f"Error during similarity search: {e}")
            return "", []

    def clear_vectorstore(self):
        """Clears all vectorized document records from the database disk space."""
        self.vectorstore = None
        if os.path.exists(DB_DIR):
            try:
                # Use retry logic to delete folder if locked briefly by background processes
                shutil.rmtree(DB_DIR)
                logger.info("Deleted existing Chroma database files.")
            except Exception as e:
                logger.error(f"Could not purge Chroma directory: {e}")
        os.makedirs(DB_DIR, exist_ok=True)

    def get_document_chunks(self, document_name: str) -> list:
        """
        Retrieves all chunk contents and page indices for a specific document from ChromaDB.
        Used for the dynamic Document Text Explorer interface.
        """
        if not self.vectorstore:
            self._init_vectorstore()
            if not self.vectorstore:
                return []
        try:
            db_data = self.vectorstore.get()
            if not db_data or 'metadatas' not in db_data or 'documents' not in db_data:
                return []
                
            chunks = []
            for i, metadata in enumerate(db_data['metadatas']):
                if metadata and 'source' in metadata:
                    if os.path.basename(metadata['source']) == document_name:
                        page = metadata.get('page', 0) + 1  # 1-indexed
                        chunks.append({
                            "page": page,
                            "content": db_data['documents'][i]
                        })
            # Sort by page number chronologically
            chunks.sort(key=lambda x: x["page"])
            return chunks
        except Exception as e:
            logger.error(f"Error fetching document chunks: {e}")
            return []
