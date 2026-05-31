import logging
from rag import RAGManager
from granite_service import GraniteService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Chatbot")

class AdmissionChatbot:
    def __init__(self):
        """
        Initializes the chatbot with the RAG manager and Granite watsonx.ai service.
        """
        self.rag_manager = RAGManager()
        self.granite_service = GraniteService()

    def ask(self, question: str) -> dict:
        """
        Processes a user question by searching for relevant information in the
        official PDF database, formatting the retrieval prompt, invoking IBM Granite,
        and structuring the final response with source citations.
        
        Returns:
            dict: {
                "answer": str,
                "sources": list[str]
            }
        """
        question = question.strip()
        if not question:
            return {
                "answer": "Please enter a valid question.",
                "sources": []
            }

        # 1. Similarity Search to retrieve relevant context and source documents
        context, sources = self.rag_manager.retrieve_context(question)

        # 2. If no context was retrieved (database is uninitialized or empty)
        if not context or not sources:
            logger.info(f"No context retrieved for query: '{question}'")
            return {
                "answer": "I could not find this information in the admission documents.",
                "sources": []
            }

        # 3. Format the Prompt exactly as required
        prompt = f"""Answer only from the provided context.

Context:
{context}

Question:
{question}

If the answer is not available in the context, say:
"I could not find this information in the admission documents."
"""

        # 4. Invoke the IBM Granite model
        logger.info(f"Sending prompt to IBM Granite. Ingested sources: {sources}")
        raw_response = self.granite_service.generate_response(prompt)
        
        # 5. Robust post-processing to enforce the strict fallback response
        # Sometimes models express "I cannot find..." in different words; standardizing them
        # guarantees compliance with the exact requested text.
        cleaned_response = raw_response.strip()
        lower_response = cleaned_response.lower()
        
        fallback_keywords = [
            "could not find this information",
            "not available in the context",
            "not found",
            "does not mention",
            "not mentioned",
            "do not have information",
            "unable to find",
            "cannot find",
            "no information",
            "does not specify",
            "i am sorry",
            "i'm sorry",
            "not specify",
            "context provided does not"
        ]
        
        is_fallback = False
        for kw in fallback_keywords:
            if kw in lower_response:
                is_fallback = True
                break
                
        # If the response is extremely short, empty, or flags as fallback, return the strict fallback phrase
        if is_fallback or len(cleaned_response) < 5:
            logger.info("Granite response flagged as fallback. Standardizing response.")
            final_answer = "I could not find this information in the admission documents."
            sources = [] # No valid sources since it was not found
        else:
            final_answer = cleaned_response

        return {
            "answer": final_answer,
            "sources": sources
        }
