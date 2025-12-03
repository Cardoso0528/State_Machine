"""
Neumotron API Client
Wrapper for NVIDIA Neumotron API interactions
"""
import os
import json
import requests
import base64
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv

load_dotenv()

DEFAULT_NVIDIA_API_URL = "https://integrate.api.nvidia.com/v1/chat/completions"


class NeumotronClient:
    """Client for interacting with NVIDIA Neumotron API"""
    
    def __init__(
        self, 
        api_key: Optional[str] = None, 
        api_url: Optional[str] = None,
        image_api_key: Optional[str] = None,
        image_api_url: Optional[str] = None
    ):
        """
        Initialize Neumotron client
        
        Args:
            api_key: Neumotron API key (defaults to NEUMOTRON_API_KEY env var)
            api_url: Neumotron API URL (defaults to NEUMOTRON_API_URL env var)
            image_api_key: API key for image-to-text operations (defaults to NEUMOTRON_IMAGE_API_KEY env var)
            image_api_url: API URL for image operations (defaults to NEUMOTRON_IMAGE_API_URL or api_url)
        """
        self.api_key = api_key or os.getenv("NEUMOTRON_API_KEY")

        env_api_url = api_url or os.getenv("NEUMOTRON_API_URL")
        self.api_url = self._normalize_nvidia_url(env_api_url) if env_api_url else DEFAULT_NVIDIA_API_URL

        self.image_api_key = image_api_key or os.getenv("NEUMOTRON_IMAGE_API_KEY") or self.api_key

        env_image_api_url = image_api_url or os.getenv("NEUMOTRON_IMAGE_API_URL") or self.api_url
        self.image_api_url = self._normalize_nvidia_url(env_image_api_url)
        
        if not self.api_key:
            raise ValueError("Neumotron API key is required. Set NEUMOTRON_API_KEY environment variable.")
        if not self.api_url:
            raise ValueError("Neumotron API URL is required. Set NEUMOTRON_API_URL environment variable.")
        
        # Check if using OpenRouter (based on API URL)
        is_openrouter = "openrouter.ai" in self.api_url if self.api_url else False
        is_image_openrouter = "openrouter.ai" in self.image_api_url if self.image_api_url else False
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # OpenRouter requires additional headers
        if is_openrouter:
            self.headers["HTTP-Referer"] = "https://github.com/your-repo"  # Optional but recommended
            self.headers["X-Title"] = "State Machine to Circuit Converter"
        
        # Separate headers for image operations
        self.image_headers = {
            "Authorization": f"Bearer {self.image_api_key}",
            "Content-Type": "application/json"
        }
        
        if is_image_openrouter:
            self.image_headers["HTTP-Referer"] = "https://github.com/your-repo"
            self.image_headers["X-Title"] = "State Machine to Circuit Converter"

        # Default models can be overridden via environment variables
        self.default_text_model = os.getenv("NEUMOTRON_TEXT_MODEL")
        self.default_image_model = os.getenv("NEUMOTRON_IMAGE_MODEL")

        if not self.default_text_model:
            if is_openrouter:
                # Free / low-cost text model on OpenRouter
                self.default_text_model = "meta-llama/llama-3.1-8b-instruct"
            else:
                self.default_text_model = "nvidia/nemotron-4-340b-instruct"

        if not self.default_image_model:
            if is_image_openrouter:
                # GPT-4o mini supports OpenAI compatible multimodal image inputs
                self.default_image_model = "openai/gpt-4o-mini"
            else:
                self.default_image_model = self.default_text_model

    @staticmethod
    def _normalize_nvidia_url(url: Optional[str]) -> Optional[str]:
        """
        NVIDIA recently moved public LLM endpoints under integrate.api.nvidia.com.
        Automatically rewrite legacy hosts to avoid TLS hostname mismatches.
        """
        if not url:
            return url
        if url.startswith("https://api.nvidia.com/"):
            return url.replace("https://api.nvidia.com/", "https://integrate.api.nvidia.com/", 1)
        return url
    
    def _encode_image(self, image_path: str) -> str:
        """Encode image to base64 for API"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def chat_completion(
        self,
        messages: List[Dict[str, Any]],
        model: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        image_path: Optional[str] = None
    ) -> str:
        """
        Send chat completion request to Neumotron API
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model name to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            image_path: Optional path to image file for vision models
            
        Returns:
            Response text from the model
        """
        # Determine model based on API provider and whether image is provided
        if model is None:
            model = self.default_image_model if image_path else self.default_text_model
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        # Add image if provided (for vision models)
        if image_path:
            image_base64 = self._encode_image(image_path)
            # Add image to the last user message
            if messages and messages[-1].get("role") == "user":
                user_message = messages[-1]
                user_content = user_message.get("content", "")
                text_content = ""

                if isinstance(user_content, str):
                    text_content = user_content
                elif isinstance(user_content, list):
                    # Preserve existing text portion if one already exists
                    for part in user_content:
                        if isinstance(part, dict) and part.get("type") == "text":
                            text_content = part.get("text", "")
                            break

                user_message["content"] = []
                if text_content:
                    user_message["content"].append({
                        "type": "text",
                        "text": text_content
                    })
                user_message["content"].append({
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_base64}"
                    }
                })
        
        # Use image API key and URL if image is provided
        headers = self.image_headers if image_path else self.headers
        api_url = self.image_api_url if image_path else self.api_url
        
        try:
            response = requests.post(
                api_url,
                headers=headers,
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Extract message content from response
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"]
            else:
                raise ValueError(f"Unexpected API response format: {result}")
        except requests.exceptions.HTTPError as http_err:
            status_code = http_err.response.status_code if http_err.response else "unknown"
            reason = http_err.response.reason if http_err.response else "HTTPError"
            detail = ""
            if http_err.response is not None:
                try:
                    error_payload = http_err.response.json()
                    if isinstance(error_payload, dict):
                        detail = error_payload.get("error") or error_payload.get("message") or json.dumps(error_payload)
                    else:
                        detail = str(error_payload)
                except ValueError:
                    detail = http_err.response.text
            raise Exception(f"API request failed ({status_code} {reason}): {detail}") from http_err
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {str(e)}") from e
    
    def extract_structured_data(self, prompt: str, image_path: Optional[str] = None) -> str:
        """
        Extract structured data using Neumotron
        
        Args:
            prompt: Prompt for extraction
            image_path: Optional image path for vision analysis
            
        Returns:
            Extracted structured data as JSON string
        """
        messages = [
            {
                "role": "system",
                "content": "You are an expert at analyzing state machines and digital logic circuits. Provide detailed, structured responses in JSON format when requested."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        return self.chat_completion(messages, image_path=image_path)
    
    def generate_code(self, prompt: str, language: str = "verilog") -> str:
        """
        Generate code using Neumotron
        
        Args:
            prompt: Prompt for code generation
            language: Target language (verilog, python, etc.)
            
        Returns:
            Generated code
        """
        messages = [
            {
                "role": "system",
                "content": f"You are an expert {language} programmer. Generate clean, well-commented, and correct code."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        return self.chat_completion(messages, temperature=0.3)
