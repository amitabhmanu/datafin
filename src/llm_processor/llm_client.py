"""
LLM Client Module - Interface with OpenAI and Anthropic APIs
"""

import os
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import time
import logging

# Import API clients
try:
    import openai
except ImportError:
    openai = None

try:
    import anthropic
except ImportError:
    anthropic = None


@dataclass
class LLMResponse:
    """Represents a response from an LLM"""
    content: str
    model: str
    provider: str
    usage: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None


class LLMClient:
    """Client for interacting with various LLM providers"""
    
    def __init__(self, 
                 api_key: Optional[str] = None,
                 provider: str = "openai",
                 model: str = "gpt-3.5-turbo",
                 max_retries: int = 3,
                 retry_delay: float = 1.0):
        """
        Initialize LLM client
        
        Args:
            api_key: API key for the provider (if None, will try to get from env)
            provider: LLM provider ('openai' or 'anthropic')
            model: Model name to use
            max_retries: Maximum number of retry attempts
            retry_delay: Delay between retries in seconds
        """
        self.provider = provider.lower()
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Get API key
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = self._get_api_key_from_env()
        
        # Initialize provider-specific client
        self.client = self._initialize_client()
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
    
    def _get_api_key_from_env(self) -> str:
        """Get API key from environment variables"""
        if self.provider == "openai":
            # Use configuration for OpenAI API key
            from config.settings import OPENAI_API_KEY
            key = OPENAI_API_KEY
        elif self.provider == "anthropic":
            from config.settings import ANTHROPIC_API_KEY
            key = ANTHROPIC_API_KEY
            if not key:
                raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
        
        return key
    
    def _initialize_client(self):
        """Initialize the appropriate client based on provider"""
        if self.provider == "openai":
            if not openai:
                raise ImportError("OpenAI library not installed. Run: pip install openai")
            return openai.OpenAI(api_key=self.api_key)
        
        elif self.provider == "anthropic":
            if not anthropic:
                raise ImportError("Anthropic library not installed. Run: pip install anthropic")
            return anthropic.Anthropic(api_key=self.api_key)
        
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def generate_response(self, 
                         prompt: str,
                         system_message: Optional[str] = None,
                         temperature: float = 0.1,
                         max_tokens: Optional[int] = None,
                         **kwargs) -> LLMResponse:
        """
        Generate a response from the LLM
        
        Args:
            prompt: User prompt/message
            system_message: System message to set context
            temperature: Response randomness (0.0 = deterministic, 1.0 = random)
            max_tokens: Maximum tokens in response
            **kwargs: Additional provider-specific parameters
            
        Returns:
            LLMResponse object containing the response
            
        Raises:
            Exception: For API errors or other issues
        """
        for attempt in range(self.max_retries):
            try:
                if self.provider == "openai":
                    return self._generate_openai_response(
                        prompt, system_message, temperature, max_tokens, **kwargs
                    )
                elif self.provider == "anthropic":
                    return self._generate_anthropic_response(
                        prompt, system_message, temperature, max_tokens, **kwargs
                    )
                else:
                    raise ValueError(f"Unsupported provider: {self.provider}")
                    
            except Exception as e:
                self.logger.warning(f"Attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                else:
                    raise Exception(f"Failed to generate response after {self.max_retries} attempts: {e}")
    
    def _generate_openai_response(self, 
                                 prompt: str,
                                 system_message: Optional[str],
                                 temperature: float,
                                 max_tokens: Optional[int],
                                 **kwargs) -> LLMResponse:
        """Generate response using OpenAI API"""
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        # Prepare parameters
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            **kwargs
        }
        
        if max_tokens:
            params["max_tokens"] = max_tokens
        
        # Make API call
        response = self.client.chat.completions.create(**params)
        
        # Extract response content
        content = response.choices[0].message.content
        
        # Extract usage information
        usage = None
        if hasattr(response, 'usage'):
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
        
        return LLMResponse(
            content=content,
            model=self.model,
            provider="openai",
            usage=usage,
            metadata={"response_id": response.id}
        )
    
    def _generate_anthropic_response(self, 
                                    prompt: str,
                                    system_message: Optional[str],
                                    temperature: float,
                                    max_tokens: Optional[int],
                                    **kwargs) -> LLMResponse:
        """Generate response using Anthropic API"""
        # Prepare parameters
        params = {
            "model": self.model,
            "max_tokens": max_tokens or 1000,
            "temperature": temperature,
            **kwargs
        }
        
        # Anthropic uses a single message with optional system message
        if system_message:
            params["system"] = system_message
            params["messages"] = [{"role": "user", "content": prompt}]
        else:
            params["messages"] = [{"role": "user", "content": prompt}]
        
        # Make API call
        response = self.client.messages.create(**params)
        
        # Extract response content
        content = response.content[0].text
        
        # Extract usage information
        usage = None
        if hasattr(response, 'usage'):
            usage = {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens
            }
        
        return LLMResponse(
            content=content,
            model=self.model,
            provider="anthropic",
            usage=usage,
            metadata={"response_id": response.id}
        )
    
    def batch_generate(self, 
                       prompts: List[str],
                       system_message: Optional[str] = None,
                       **kwargs) -> List[LLMResponse]:
        """
        Generate responses for multiple prompts
        
        Args:
            prompts: List of prompts to process
            system_message: System message to use for all prompts
            **kwargs: Additional parameters for generate_response
            
        Returns:
            List of LLMResponse objects
        """
        responses = []
        
        for prompt in prompts:
            try:
                response = self.generate_response(
                    prompt, system_message, **kwargs
                )
                responses.append(response)
                
                # Add small delay between requests to avoid rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                self.logger.error(f"Failed to generate response for prompt: {e}")
                # Create error response
                error_response = LLMResponse(
                    content=f"Error: {str(e)}",
                    model=self.model,
                    provider=self.provider,
                    metadata={"error": True, "error_message": str(e)}
                )
                responses.append(error_response)
        
        return responses
    
    def get_available_models(self) -> List[str]:
        """Get list of available models for the current provider"""
        if self.provider == "openai":
            try:
                models = self.client.models.list()
                return [model.id for model in models.data]
            except Exception as e:
                self.logger.warning(f"Failed to get models: {e}")
                return ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo-preview"]
        
        elif self.provider == "anthropic":
            # Anthropic has a fixed set of models
            return ["claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"]
        
        return []
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate the number of tokens in text (rough approximation)
        
        Args:
            text: Text to estimate tokens for
            
        Returns:
            Estimated token count
        """
        # Rough approximation: 1 token ≈ 4 characters for English text
        return len(text) // 4
    
    def validate_prompt_length(self, prompt: str, max_tokens: int = 4000) -> bool:
        """
        Check if prompt is within reasonable length limits
        
        Args:
            prompt: Prompt to validate
            max_tokens: Maximum allowed tokens
            
        Returns:
            True if prompt is within limits
        """
        estimated_tokens = self.estimate_tokens(prompt)
        return estimated_tokens <= max_tokens
