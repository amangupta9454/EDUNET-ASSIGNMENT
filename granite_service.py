import os
import logging
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("GraniteService")

class GraniteService:
    def __init__(self):
        # Load environment variables
        load_dotenv()
        self.api_key = os.getenv("IBM_API_KEY")
        self.project_id = os.getenv("PROJECT_ID")
        self.url = os.getenv("IBM_URL", "https://us-south.ml.cloud.ibm.com")
        self.model_id = os.getenv("GRANITE_MODEL_ID", "ibm/granite-4-h-small")
        
        self.is_configured = True
        
        # Check if credentials are placeholders or empty
        if (not self.api_key or 
            not self.project_id or 
            "your_" in self.api_key.lower() or 
            "your_" in self.project_id.lower() or 
            self.api_key == "YOUR_IBM_API_KEY" or
            self.project_id == "YOUR_PROJECT_ID"):
            
            self.is_configured = False
            logger.warning("IBM watsonx.ai credentials are not configured in the .env file. Running in MOCK MODE.")
            
        self.model = None
        if self.is_configured:
            self._connect()

    def _connect(self) -> bool:
        """Internal helper to connect to IBM watsonx.ai client."""
        try:
            from ibm_watsonx_ai import Credentials
            from ibm_watsonx_ai.foundation_models import ModelInference
            
            credentials = Credentials(
                url=self.url,
                api_key=self.api_key
            )
            self.model = ModelInference(
                model_id=self.model_id,
                credentials=credentials,
                project_id=self.project_id
            )
            logger.info(f"IBM Granite model '{self.model_id}' successfully initialized.")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize IBM Granite Model: {e}")
            self.is_configured = False
            return False

    def update_credentials(self, api_key: str, project_id: str, model_id: str, url: str = None) -> tuple:
        """
        Dynamically updates watsonx.ai credentials from the Streamlit UI and refreshes the connection.
        Returns:
            (success_status: bool, message: str)
        """
        self.api_key = api_key.strip()
        self.project_id = project_id.strip()
        if model_id:
            self.model_id = model_id.strip()
        if url:
            self.url = url.strip()

        # Check for empty or default placeholder strings
        if (not self.api_key or 
            not self.project_id or 
            "your_" in self.api_key.lower() or 
            "your_" in self.project_id.lower() or 
            self.api_key == "YOUR_IBM_API_KEY" or
            self.project_id == "YOUR_PROJECT_ID"):
            
            self.is_configured = False
            self.model = None
            return False, "Credentials are not set. Running in Demo Mode (Mocked Outputs)."

        self.is_configured = True
        success = self._connect()
        if success:
            return True, f"Successfully connected to watsonx.ai model {self.model_id}!"
        else:
            return False, "Failed to connect to watsonx.ai. Verify your API key, Project ID, or regional URL."

    def generate_response(self, prompt: str, params: dict = None) -> str:
        """
        Generates a response from the IBM Granite model or a mock response if not configured.
        """
        if not self.is_configured:
            return self._mock_generate(prompt)
            
        default_params = {
            "decoding_method": "greedy",
            "max_new_tokens": 600,
            "min_new_tokens": 1,
            "temperature": 0.0,  # Factual retrieval prompt benefits from 0.0 temperature
        }
        if params:
            default_params.update(params)
            
        try:
            response = self.model.generate(prompt=prompt, params=default_params)
            generated_text = response['results'][0]['generated_text']
            return generated_text.strip()
        except Exception as e:
            logger.error(f"Error calling watsonx.ai Granite model: {e}")
            return f"Error communicating with IBM watsonx.ai: {str(e)}"
            
    def _mock_generate(self, prompt: str) -> str:
        """
        Generates a smart mock response for testing when watsonx.ai credentials are not yet configured.
        Extracts factual information from the prompt context.
        """
        context_header = "Context:\n"
        question_header = "\nQuestion:\n"
        
        context = ""
        question = ""
        
        if context_header in prompt and question_header in prompt:
            parts = prompt.split(context_header)
            subparts = parts[1].split(question_header)
            context = subparts[0].strip()
            # Extract question part
            question_part = subparts[1].split("\n\nIf the answer")[0].strip()
            question = question_part
        else:
            context = prompt
            question = "your query"
            
        # Strict instruction check
        if not context or "No relevant documents found" in context or len(context.strip()) < 10:
            return "I could not find this information in the admission documents."
            
        # Clean context and segment into sentences
        import re
        # Basic sentence splitting keeping numbers, abbreviations, decimals intact
        sentences = re.split(r'(?<=[.!?])\s+', context)
        
        # Parse query keywords to find the most relevant sentence
        keywords = [w.lower() for w in re.findall(r'\w+', question) 
                    if len(w) > 3 and w.lower() not in ['what', 'when', 'where', 'which', 'who', 'whom', 'how', 'why', 'is', 'are', 'was', 'were', 'the', 'for', 'and', 'with', 'about', 'this', 'that', 'these', 'those']]
        
        # Scoring sentences against question keywords
        scored_sentences = []
        for sentence in sentences:
            score = sum(2 for kw in keywords if kw in sentence.lower())
            
            # Additional score weight for matches with admission intent (eligibility, fee, scholarship)
            for key_term in ['fee', 'rs.', 'scholarship', 'eligibility', 'eligible', 'percent', '%', 'hostel', 'date', 'admission', 'apply']:
                if key_term in question.lower() and key_term in sentence.lower():
                    score += 3
            
            if score > 0:
                scored_sentences.append((score, sentence))
                
        # Sort sentences by score descending
        scored_sentences.sort(key=lambda x: x[0], reverse=True)
        
        if scored_sentences:
            # Group top 3 highest scoring matching sentences to compile the response
            best_sentences = [item[1] for item in scored_sentences[:3]]
            response_content = " ".join(best_sentences)
            return f"[DEMO - MOCK MODE]\n{response_content}"
            
        # Check for specific admission keywords for a fallback mock answer
        if "hostel" in question.lower():
            for s in sentences:
                if "hostel" in s.lower() or "room" in s.lower() or "mess" in s.lower():
                    return f"[DEMO - MOCK MODE]\n{s}"
        if "fee" in question.lower() or "rs." in question.lower():
            for s in sentences:
                if "fee" in s.lower() or "charge" in s.lower() or "rs." in s.lower():
                    return f"[DEMO - MOCK MODE]\n{s}"
        if "scholarship" in question.lower():
            for s in sentences:
                if "scholarship" in s.lower() or "financial" in s.lower() or "merit" in s.lower():
                    return f"[DEMO - MOCK MODE]\n{s}"
                    
        # Since this is Mock Mode, if there are no matching keywords at all, standardizing to:
        return "I could not find this information in the admission documents."
