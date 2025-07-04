"""
DeepSeek R1 Local Model Implementation

This module provides local inference using DeepSeek R1 model for resume optimization tasks.
Uses quantization for efficient local deployment.
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import logging
from typing import Dict, List, Optional
import gc

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DeepSeekLocalModel:
    """Local DeepSeek R1 model for text generation"""
    
    def __init__(self, model_name: str = "deepseek-ai/deepseek-coder-1.3b-instruct", 
                 use_quantization: bool = True, device: str = "auto"):
        """
        Initialize DeepSeek local model
        
        Args:
            model_name (str): Model name from HuggingFace
            use_quantization (bool): Whether to use 4-bit quantization
            device (str): Device to load model on ('auto', 'cpu', 'cuda', 'mps')
        """
        self.model_name = model_name
        self.use_quantization = use_quantization
        self.device = self._get_device(device)
        self.model = None
        self.tokenizer = None
        self.is_loaded = False
        self.response_cache = {}  # Simple cache for repeated prompts
        
        logger.info(f"Initializing DeepSeek model: {model_name}")
        logger.info(f"Device: {self.device}, Quantization: {use_quantization}")
    
    def _get_device(self, device: str) -> str:
        """Determine the best available device"""
        if device == "auto":
            if torch.cuda.is_available():
                return "cuda"
            elif torch.backends.mps.is_available():
                return "mps"
            else:
                return "cpu"
        return device
    
    def _should_use_quantization(self) -> bool:
        """Determine if quantization should be used based on device"""
        # Only use quantization on CUDA devices
        return self.use_quantization and self.device == "cuda"
    
    def load_model(self):
        """Load the model and tokenizer"""
        try:
            logger.info("Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )
            
            # Set pad token if not present
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            logger.info("Loading model...")
            
            if self._should_use_quantization():
                # Use 4-bit quantization for memory efficiency (CUDA only)
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                )
                
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    quantization_config=quantization_config,
                    device_map="auto",
                    trust_remote_code=True,
                    torch_dtype=torch.float16,
                )
            else:
                # Load without quantization (CPU/MPS)
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    device_map="auto" if self.device != "cpu" else None,
                    trust_remote_code=True,
                    torch_dtype=torch.float16 if self.device != "cpu" else torch.float32,
                )
            
            self.is_loaded = True
            logger.info("Model loaded successfully!")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def generate_text(self, prompt: str, max_new_tokens: int = 256, 
                     temperature: float = 0.5, top_p: float = 0.9) -> str:
        """
        Generate text using the loaded model
        
        Args:
            prompt (str): Input prompt
            max_new_tokens (int): Maximum number of tokens to generate (reduced for speed)
            temperature (float): Sampling temperature (reduced for consistency)
            top_p (float): Top-p sampling parameter
            
        Returns:
            str: Generated text
        """
        if not self.is_loaded:
            self.load_model()
        
        # Check cache first
        cache_key = f"{prompt[:100]}_{max_new_tokens}_{temperature}"  # Truncate for cache key
        if cache_key in self.response_cache:
            logger.info("Using cached response for faster inference")
            return self.response_cache[cache_key]
        
        try:
            # Format prompt for DeepSeek
            formatted_prompt = self._format_prompt(prompt)
            
            # Tokenize input
            inputs = self.tokenizer(
                formatted_prompt,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=1024  # Reduced from 2048 for speed
            )
            
            # Move to device
            if self.device != "cpu":
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate with optimized parameters
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    repetition_penalty=1.1,  # Prevent repetition
                    early_stopping=True,  # Stop early if possible
                )
            
            # Decode output
            generated_text = self.tokenizer.decode(
                outputs[0][inputs['input_ids'].shape[1]:],
                skip_special_tokens=True
            )
            
            # Clean up the response
            cleaned_text = generated_text.strip()
            
            # Remove any remaining special tokens
            cleaned_text = cleaned_text.replace("<|im_end|>", "").replace("<|im_start|>", "").strip()
            
            # Cache the result
            self.response_cache[cache_key] = cleaned_text
            
            return cleaned_text
            
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            return f"Error: {str(e)}"
    
    def _format_prompt(self, prompt: str) -> str:
        """Format prompt for DeepSeek model"""
        # DeepSeek instruction format
        return f"<|im_start|>system\nYou are a helpful AI assistant specialized in resume optimization and job application enhancement.<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n"
    
    def rewrite_resume_bullet(self, bullet: str, target_skills: List[str] = None, 
                            job_description: str = "") -> str:
        """
        Rewrite a resume bullet to include target skills
        
        Args:
            bullet (str): Original resume bullet
            target_skills (List[str]): Skills to include
            job_description (str): Job description for context
            
        Returns:
            str: Rewritten bullet
        """
        skills_text = ", ".join(target_skills) if target_skills else ""
        
        # Shorter, more focused prompt for faster processing
        prompt = f"""Rewrite this resume bullet to include {skills_text}:

Original: "{bullet}"
JD: {job_description[:200]}  # Limit JD length for speed

Rewritten:"""
        
        return self.generate_text(prompt, max_new_tokens=150, temperature=0.5)
    
    def improve_job_description(self, jd: str) -> str:
        """
        Improve a job description with more details
        
        Args:
            jd (str): Original job description
            
        Returns:
            str: Improved job description
        """
        # Shorter prompt for faster processing
        prompt = f"""Improve this job description:

Original: "{jd}"

Improved:"""
        
        return self.generate_text(prompt, max_new_tokens=200, temperature=0.5)
    
    def generate_summary(self, role: str, experience_years: int, 
                        key_skills: List[str] = None) -> str:
        """
        Generate a professional summary
        
        Args:
            role (str): Job role/title
            experience_years (int): Years of experience
            key_skills (List[str]): Key skills to highlight
            
        Returns:
            str: Professional summary
        """
        skills_text = ", ".join(key_skills) if key_skills else "various technologies"
        
        # Shorter prompt for faster processing
        prompt = f"""Generate a professional summary for a {role} with {experience_years} years of experience.

Skills: {skills_text}

Summary:"""
        
        return self.generate_text(prompt, max_new_tokens=100, temperature=0.5)
    
    def unload_model(self):
        """Unload model to free memory"""
        if self.model is not None:
            del self.model
            del self.tokenizer
            self.model = None
            self.tokenizer = None
            self.is_loaded = False
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info("Model unloaded and memory freed")

# Global instance
deepseek_model = None

def get_deepseek_model() -> DeepSeekLocalModel:
    """Get or create global DeepSeek model instance"""
    global deepseek_model
    if deepseek_model is None:
        deepseek_model = DeepSeekLocalModel()
    return deepseek_model

def generate_with_deepseek(prompt: str, **kwargs) -> str:
    """Generate text using DeepSeek R1"""
    model = get_deepseek_model()
    return model.generate_text(prompt, **kwargs)

def rewrite_with_deepseek(bullet: str, target_skills: List[str] = None, 
                         job_description: str = "") -> str:
    """Rewrite resume bullet using DeepSeek R1"""
    model = get_deepseek_model()
    return model.rewrite_resume_bullet(bullet, target_skills, job_description)

def improve_jd_with_deepseek(jd: str) -> str:
    """Improve job description using DeepSeek R1"""
    model = get_deepseek_model()
    return model.improve_job_description(jd)

def generate_summary_with_deepseek(role: str, experience_years: int, 
                                  key_skills: List[str] = None) -> str:
    """Generate professional summary using DeepSeek R1"""
    model = get_deepseek_model()
    return model.generate_summary(role, experience_years, key_skills) 