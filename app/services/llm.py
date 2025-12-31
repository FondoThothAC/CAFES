import requests
import os
import google.generativeai as genai
import json

class LLMService:
    def __init__(self):
        self.ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/api/generate")
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.preferred_model = "llama3" # Or user defined

        if self.gemini_key:
            genai.configure(api_key=self.gemini_key)

    def generate_text(self, prompt: str, use_online: bool = False, model_name: str = "llama3"):
        """
        Genera texto usando Ollama por defecto, o Gemini si use_online es True
        o si Ollama falla.
        """
        if use_online and self.gemini_key:
            return self._call_gemini(prompt)

        try:
            return self._call_ollama(prompt, model_name)
        except Exception as e:
            print(f"Ollama Unreachable: {e}. Falling back to Gemini.")
            if self.gemini_key:
                return self._call_gemini(prompt)
            else:
                return "Error: Ollama not reachable and no Gemini Key provided."

    def _call_ollama(self, prompt, model_name):
        payload = {
            "model": model_name,
            "prompt": prompt,
            "stream": False
        }
        resp = requests.post(self.ollama_url, json=payload)
        resp.raise_for_status()
        return resp.json().get("response", "")

    def get_available_models(self):
        """
        Consulta a Ollama local (GET /api/tags) para ver qué modelos hay instalados.
        """
        # La URL base suele ser .../api/generate. Queremos .../api/tags
        tags_url = self.ollama_url.replace("/generate", "/tags")
        
        try:
            resp = requests.get(tags_url, timeout=2) # Timeout corto por si no está corriendo
            resp.raise_for_status()
            data = resp.json()
            # Devuelve una lista de nombres, ej: ["llama3:latest", "mistral:latest"]
            return [model['name'] for model in data.get('models', [])]
        except Exception as e:
            print(f"Could not fetch models from Ollama: {e}")
            return ["llama3", "mistral"] # Default fallback

    def _call_gemini(self, prompt):
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        return response.text
