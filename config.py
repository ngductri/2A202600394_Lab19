# config.py
import os
import requests
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# Common Constants
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'gemini').lower() # 'gemini' or 'ollama'
CORPUS_PATH = os.getenv('CORPUS_PATH', 'tech_company_corpus.txt')
TRIPLES_FILE = os.getenv('TRIPLES_FILE', 'extracted_triples.json')

# Gemini Config
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-1.5-flash')

# Ollama Config (Can be local or cloud URL)
OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3')
OLLAMA_API_KEY = os.getenv('OLLAMA_API_KEY')

class OllamaWrapper:
    def __init__(self, model_name, base_url, api_key=None):
        self.model_name = model_name
        self.base_url = base_url
        headers = {}
        if api_key:
            headers['Authorization'] = f'Bearer {api_key}'
        
        from ollama import Client
        self.client = Client(host=base_url, headers=headers)

    def generate_content(self, prompt):
        """Giả lập phương thức của Gemini bằng thư viện ollama"""
        try:
            # Sử dụng chat API để ổn định hơn
            response = self.client.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': prompt}],
            )
            
            class MockResponse:
                def __init__(self, text):
                    self.text = text
            
            return MockResponse(response['message']['content'])
        except Exception as e:
            raise Exception(f"Ollama Cloud Error: {e}")

def get_model():
    if LLM_PROVIDER == 'ollama':
        print(f"[*] Configuring Ollama ({OLLAMA_MODEL}) at {OLLAMA_BASE_URL}...")
        return OllamaWrapper(OLLAMA_MODEL, OLLAMA_BASE_URL, OLLAMA_API_KEY), OLLAMA_MODEL
    else:
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not found in .env file.")
        print(f"[*] Configuring Gemini ({GEMINI_MODEL})...")
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        return model, GEMINI_MODEL
