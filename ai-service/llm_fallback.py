"""
LLM Fallback Handler for Resume Optimizer Application

This module provides automatic fallback between different LLM providers when API limits are exceeded.
Priority order: OpenAI -> Gemini Pro -> Anthropic Claude -> Others
"""

import os
import time
import logging
from typing import Dict, List, Optional, Any
from enum import Enum
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMProvider(Enum):
    """Enum for different LLM providers"""
    OPENAI = "openai"
    GEMINI = "gemini"
    ANTHROPIC = "anthropic"
    COHERE = "cohere"
    TOGETHER = "together"
    HUGGINGFACE = "huggingface"
    OLLAMA = "ollama"
    DEEPSEEK_LOCAL = "deepseek_local"

class LLMFallbackHandler:
    """
    Handles automatic fallback between different LLM providers
    """
    
    def __init__(self):
        self.provider_priority = [
            # LLMProvider.OPENAI,  # Commented out - using DeepSeek local instead
            # LLMProvider.GEMINI,  # Commented out - using DeepSeek local instead
            # LLMProvider.ANTHROPIC,  # Commented out - using DeepSeek local instead
            # LLMProvider.COHERE,  # Commented out - using DeepSeek local instead
            # LLMProvider.TOGETHER,  # Commented out - using DeepSeek local instead
            # LLMProvider.HUGGINGFACE,  # Commented out - using DeepSeek local instead
            LLMProvider.DEEPSEEK_LOCAL,  # Primary model - local DeepSeek R1
            # LLMProvider.OLLAMA  # Commented out - using DeepSeek local instead
        ]
        
        self.provider_configs = self._load_provider_configs()
        self.current_provider = LLMProvider.DEEPSEEK_LOCAL
        self.fallback_history = []
        
    def _load_provider_configs(self) -> Dict[LLMProvider, Dict]:
        """Load configuration for each provider"""
        configs = {}
        
        # OpenAI Configuration
        configs[LLMProvider.OPENAI] = {
            'enabled': bool(os.getenv('OPENAI_API_KEY')),
            'api_key': os.getenv('OPENAI_API_KEY'),
            'models': ['gpt-3.5-turbo', 'gpt-4'],
            'default_model': 'gpt-3.5-turbo',
            'max_tokens': 800,
            'temperature': 0.7
        }
        
        # Gemini Configuration
        configs[LLMProvider.GEMINI] = {
            'enabled': bool(os.getenv('GEMINI_API_KEY')),
            'api_key': os.getenv('GEMINI_API_KEY'),
            'models': ['gemini-1.5-pro', 'gemini-1.5-flash'],
            'default_model': 'gemini-1.5-pro',
            'max_tokens': 800,
            'temperature': 0.7
        }
        
        # Anthropic Configuration
        configs[LLMProvider.ANTHROPIC] = {
            'enabled': bool(os.getenv('ANTHROPIC_API_KEY')),
            'api_key': os.getenv('ANTHROPIC_API_KEY'),
            'models': ['claude-3-haiku-20240307', 'claude-3-sonnet-20240229', 'claude-3-opus-20240229'],
            'default_model': 'claude-3-haiku-20240307',
            'max_tokens': 800,
            'temperature': 0.7
        }
        
        # Cohere Configuration
        configs[LLMProvider.COHERE] = {
            'enabled': bool(os.getenv('COHERE_API_KEY')),
            'api_key': os.getenv('COHERE_API_KEY'),
            'models': ['command-r-plus', 'command-r'],
            'default_model': 'command-r-plus',
            'max_tokens': 800,
            'temperature': 0.7
        }
        
        # Together.ai Configuration
        configs[LLMProvider.TOGETHER] = {
            'enabled': bool(os.getenv('TOGETHER_API_KEY')),
            'api_key': os.getenv('TOGETHER_API_KEY'),
            'models': ['mistralai/Mistral-7B-Instruct-v0.1', 'meta-llama/Llama-3-70b-chat-hf'],
            'default_model': 'mistralai/Mistral-7B-Instruct-v0.1',
            'max_tokens': 800,
            'temperature': 0.7
        }
        
        # HuggingFace Configuration
        configs[LLMProvider.HUGGINGFACE] = {
            'enabled': bool(os.getenv('HUGGINGFACE_API_KEY')),
            'api_key': os.getenv('HUGGINGFACE_API_KEY'),
            'models': ['google/flan-t5-base', 'gpt2'],
            'default_model': 'google/flan-t5-base',
            'max_tokens': 800,
            'temperature': 0.7
        }
        
        # Ollama Configuration (Local)
        configs[LLMProvider.OLLAMA] = {
            'enabled': self._check_ollama_available(),
            'api_key': None,
            'models': ['mistral', 'llama3', 'phi3'],
            'default_model': 'mistral',
            'max_tokens': 800,
            'temperature': 0.7,
            'base_url': 'http://localhost:11434'
        }
        
        # DeepSeek Local Configuration
        configs[LLMProvider.DEEPSEEK_LOCAL] = {
            'enabled': True,  # Always available if dependencies are installed
            'api_key': None,
            'models': ['deepseek-coder-1.3b-instruct', 'deepseek-coder-6.7b-instruct'],
            'default_model': 'deepseek-coder-1.3b-instruct',
            'max_tokens': 800,
            'temperature': 0.7
        }
        
        return configs
    
    def _check_ollama_available(self) -> bool:
        """Check if Ollama is running locally"""
        try:
            response = requests.get('http://localhost:11434/api/tags', timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def get_available_providers(self) -> List[LLMProvider]:
        """Get list of available providers"""
        return [provider for provider in self.provider_priority 
                if self.provider_configs[provider]['enabled']]
    
    def call_llm_with_fallback(self, prompt: str, **kwargs) -> str:
        """
        Call LLM with automatic fallback between providers
        
        Args:
            prompt (str): The prompt to send to the LLM
            **kwargs: Additional parameters for the LLM call
            
        Returns:
            str: Response from the LLM
            
        Raises:
            Exception: If all providers fail
        """
        available_providers = self.get_available_providers()
        
        if not available_providers:
            raise Exception("No LLM providers are available. Please check your API keys and configurations.")
        
        last_error = None
        
        for provider in available_providers:
            try:
                logger.info(f"Attempting to use {provider.value}...")
                response = self._call_provider(provider, prompt, **kwargs)
                
                # Log successful fallback
                if provider != LLMProvider.OPENAI:
                    self.fallback_history.append({
                        'timestamp': time.time(),
                        'from_provider': self.current_provider.value,
                        'to_provider': provider.value,
                        'success': True
                    })
                
                self.current_provider = provider
                logger.info(f"Successfully used {provider.value}")
                return response
                
            except Exception as e:
                last_error = e
                logger.warning(f"Failed to use {provider.value}: {str(e)}")
                
                # Log failed attempt
                self.fallback_history.append({
                    'timestamp': time.time(),
                    'from_provider': self.current_provider.value,
                    'to_provider': provider.value,
                    'success': False,
                    'error': str(e)
                })
                
                continue
        
        # If we get here, all providers failed - use simple fallback
        logger.warning("All LLM providers failed. Using simple fallback system.")
        try:
            from .simple_fallback import rewrite_with_simple_fallback
            return rewrite_with_simple_fallback(prompt, **kwargs)
        except ImportError:
            try:
                from simple_fallback import rewrite_with_simple_fallback
                return rewrite_with_simple_fallback(prompt, **kwargs)
            except Exception as fallback_error:
                raise Exception(f"All LLM providers and simple fallback failed. Last error: {str(last_error)}")
    
    def _call_provider(self, provider: LLMProvider, prompt: str, **kwargs) -> str:
        """Call a specific LLM provider"""
        config = self.provider_configs[provider]
        
        if provider == LLMProvider.OPENAI:
            return self._call_openai(prompt, config, **kwargs)
        elif provider == LLMProvider.GEMINI:
            return self._call_gemini(prompt, config, **kwargs)
        elif provider == LLMProvider.ANTHROPIC:
            return self._call_anthropic(prompt, config, **kwargs)
        elif provider == LLMProvider.COHERE:
            return self._call_cohere(prompt, config, **kwargs)
        elif provider == LLMProvider.TOGETHER:
            return self._call_together(prompt, config, **kwargs)
        elif provider == LLMProvider.HUGGINGFACE:
            return self._call_huggingface(prompt, config, **kwargs)
        elif provider == LLMProvider.OLLAMA:
            return self._call_ollama(prompt, config, **kwargs)
        elif provider == LLMProvider.DEEPSEEK_LOCAL:
            return self._call_deepseek_local(prompt, config, **kwargs)
        else:
            raise Exception(f"Unknown provider: {provider}")
    
    def _call_openai(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call OpenAI API"""
        try:
            import openai
            client = openai.OpenAI(api_key=config['api_key'])
            
            model = kwargs.get('model', config['default_model'])
            max_tokens = kwargs.get('max_tokens', config['max_tokens'])
            temperature = kwargs.get('temperature', config['temperature'])
            
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            if "quota" in str(e).lower() or "rate limit" in str(e).lower() or "429" in str(e):
                raise Exception(f"OpenAI quota exceeded: {str(e)}")
            else:
                raise Exception(f"OpenAI error: {str(e)}")
    
    def _call_gemini(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call Google Gemini API"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=config['api_key'])
            
            model_name = kwargs.get('model', config['default_model'])
            model = genai.GenerativeModel(model_name)
            
            response = model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            raise Exception(f"Gemini error: {str(e)}")
    
    def _call_anthropic(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call Anthropic Claude API"""
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=config['api_key'])
            
            model = kwargs.get('model', config['default_model'])
            max_tokens = kwargs.get('max_tokens', config['max_tokens'])
            
            response = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.content[0].text.strip()
            
        except Exception as e:
            raise Exception(f"Anthropic error: {str(e)}")
    
    def _call_cohere(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call Cohere API"""
        try:
            import cohere
            co = cohere.Client(config['api_key'])
            
            model = kwargs.get('model', config['default_model'])
            max_tokens = kwargs.get('max_tokens', config['max_tokens'])
            temperature = kwargs.get('temperature', config['temperature'])
            
            response = co.generate(
                prompt=prompt,
                model=model,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return response.generations[0].text.strip()
            
        except Exception as e:
            raise Exception(f"Cohere error: {str(e)}")
    
    def _call_together(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call Together.ai API"""
        try:
            headers = {
                "Authorization": f"Bearer {config['api_key']}",
                "Content-Type": "application/json"
            }
            
            model = kwargs.get('model', config['default_model'])
            max_tokens = kwargs.get('max_tokens', config['max_tokens'])
            temperature = kwargs.get('temperature', config['temperature'])
            
            json_data = {
                "model": model,
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": temperature
            }
            
            response = requests.post(
                "https://api.together.xyz/v1/completions",
                headers=headers,
                json=json_data,
                timeout=30
            )
            
            if response.status_code != 200:
                raise Exception(f"Together.ai API error: {response.status_code} - {response.text}")
            
            return response.json()['choices'][0]['text'].strip()
            
        except Exception as e:
            raise Exception(f"Together.ai error: {str(e)}")
    
    def _call_huggingface(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call HuggingFace Inference API"""
        try:
            headers = {
                "Authorization": f"Bearer {config['api_key']}",
                "Content-Type": "application/json"
            }
            
            model = kwargs.get('model', config['default_model'])
            max_tokens = kwargs.get('max_tokens', config['max_tokens'])
            
            # Check if it's a T5 model (text2text-generation)
            if 't5' in model.lower() or 'flan' in model.lower():
                # T5 models use text2text-generation
                json_data = {
                    "inputs": prompt,
                    "parameters": {
                        "max_new_tokens": max_tokens,
                        "temperature": kwargs.get('temperature', config['temperature']),
                        "do_sample": True
                    }
                }
            else:
                # GPT models use text-generation
                formatted_prompt = f"Task: {prompt}\nResponse:"
                json_data = {
                    "inputs": formatted_prompt,
                    "parameters": {
                        "max_new_tokens": max_tokens,
                        "temperature": kwargs.get('temperature', config['temperature']),
                        "do_sample": True,
                        "return_full_text": False
                    }
                }
            
            response = requests.post(
                f"https://api-inference.huggingface.co/models/{model}",
                headers=headers,
                json=json_data,
                timeout=30  # Reduced timeout for faster failure
            )
            
            if response.status_code != 200:
                raise Exception(f"HuggingFace API error: {response.status_code} - {response.text}")
            
            result = response.json()
            
            # Handle different response formats
            if isinstance(result, list) and len(result) > 0:
                if 'generated_text' in result[0]:
                    # Remove the original prompt from the response
                    generated_text = result[0]['generated_text']
                    if 'formatted_prompt' in locals() and formatted_prompt in generated_text:
                        return generated_text.replace(formatted_prompt, "").strip()
                    return generated_text.strip()
                else:
                    return str(result[0]).strip()
            else:
                return str(result).strip()
            
        except Exception as e:
            raise Exception(f"HuggingFace error: {str(e)}")
    
    def _call_ollama(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call local Ollama API"""
        try:
            model = kwargs.get('model', config['default_model'])
            base_url = config['base_url']
            
            json_data = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": kwargs.get('temperature', config['temperature'])
                }
            }
            
            response = requests.post(
                f"{base_url}/api/generate",
                json=json_data,
                timeout=120
            )
            
            if response.status_code != 200:
                raise Exception(f"Ollama API error: {response.status_code} - {response.text}")
            
            return response.json()['response'].strip()
            
        except Exception as e:
            raise Exception(f"Ollama error: {str(e)}")
    
    def _call_deepseek_local(self, prompt: str, config: Dict, **kwargs) -> str:
        """Call local DeepSeek R1 model"""
        try:
            from deepseek_local import generate_with_deepseek
            
            max_tokens = kwargs.get('max_tokens', config['max_tokens'])
            temperature = kwargs.get('temperature', config['temperature'])
            
            response = generate_with_deepseek(
                prompt=prompt,
                max_new_tokens=max_tokens,
                temperature=temperature
            )
            
            return response.strip()
            
        except Exception as e:
            raise Exception(f"DeepSeek local error: {str(e)}")
    
    def get_fallback_history(self) -> List[Dict]:
        """Get the history of fallback attempts"""
        return self.fallback_history
    
    def get_current_provider(self) -> str:
        """Get the current active provider"""
        return self.current_provider.value
    
    def reset_to_primary(self):
        """Reset to primary provider (OpenAI)"""
        self.current_provider = LLMProvider.OPENAI

# Global instance
llm_handler = LLMFallbackHandler()

def rewrite_with_fallback(prompt: str, **kwargs) -> str:
    """
    Convenience function to rewrite text with automatic fallback
    
    Args:
        prompt (str): The prompt to send to the LLM
        **kwargs: Additional parameters for the LLM call
        
    Returns:
        str: Response from the LLM
    """
    return llm_handler.call_llm_with_fallback(prompt, **kwargs) 