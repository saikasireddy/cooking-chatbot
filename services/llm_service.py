"""
LLM Service - Gemini API wrapper with error handling and retry logic.
"""

import time
from typing import Optional
import google.generativeai as genai
from config.settings import get_settings
from loguru import logger


class GeminiLLMService:
    """Service for interacting with Google Gemini API."""

    def __init__(self):
        """Initialize Gemini API with configuration from settings."""
        settings = get_settings()
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        logger.info("Gemini LLM Service initialized")

    def generate_recipe_suggestions(
        self,
        pantry_text: str,
        recipes_text: str,
        user_query: str,
        max_retries: int = 3
    ) -> str:
        """
        Generate recipe suggestions based on pantry, recipes, and user query.

        Args:
            pantry_text: User's pantry inventory as text
            recipes_text: Available recipes as text
            user_query: User's question/request
            max_retries: Maximum number of retry attempts

        Returns:
            Generated response from Gemini

        Raises:
            Exception: If all retry attempts fail
        """
        prompt = self._build_recipe_prompt(pantry_text, recipes_text, user_query)

        return self.generate_with_retry(prompt, max_retries=max_retries)

    def _build_recipe_prompt(
        self,
        pantry_text: str,
        recipes_text: str,
        user_query: str
    ) -> str:
        """
        Build a structured prompt for recipe suggestions.

        Args:
            pantry_text: User's pantry inventory
            recipes_text: Available recipes
            user_query: User's question

        Returns:
            Formatted prompt string
        """
        prompt = f"""You are a helpful recipe assistant and meal planner.

AVAILABLE PANTRY INGREDIENTS:
{pantry_text}

SAMPLE RECIPES (showing available options):
{recipes_text}

USER QUESTION:
{user_query}

Please provide recipe suggestions that:
1. Use ingredients available in the pantry
2. Match the user's requirements (calories, preferences, etc.)
3. Include preparation instructions
4. Mention health benefits and nutritional information
5. Suggest substitutions if needed

Be specific, practical, and helpful in your recommendations.
"""
        return prompt

    def generate_with_retry(
        self,
        prompt: str,
        max_retries: int = 3,
        initial_delay: float = 1.0
    ) -> str:
        """
        Generate content with exponential backoff retry logic.

        Args:
            prompt: The prompt to send to Gemini
            max_retries: Maximum number of retry attempts
            initial_delay: Initial delay between retries in seconds

        Returns:
            Generated text from Gemini

        Raises:
            Exception: If all retry attempts fail
        """
        delay = initial_delay

        for attempt in range(max_retries):
            try:
                logger.info(f"Gemini API request attempt {attempt + 1}/{max_retries}")
                response = self.model.generate_content(prompt)

                if not response or not response.text:
                    raise ValueError("Empty response from Gemini API")

                logger.info("Gemini API request successful")
                return response.text

            except Exception as e:
                logger.warning(f"Gemini API attempt {attempt + 1} failed: {e}")

                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                    delay *= 2  # Exponential backoff
                else:
                    logger.error(f"All {max_retries} attempts failed for Gemini API")
                    raise Exception(f"Gemini API failed after {max_retries} attempts: {e}")

    def generate_simple(self, prompt: str) -> Optional[str]:
        """
        Simple generation without retry logic.
        Use for non-critical operations.

        Args:
            prompt: The prompt to send to Gemini

        Returns:
            Generated text or None if failed
        """
        try:
            response = self.model.generate_content(prompt)
            return response.text if response else None
        except Exception as e:
            logger.error(f"Gemini API simple generation failed: {e}")
            return None


# Global instance (singleton pattern)
_llm_service_instance: Optional[GeminiLLMService] = None


def get_llm_service() -> GeminiLLMService:
    """
    Get or create singleton LLM service instance.

    Returns:
        GeminiLLMService instance
    """
    global _llm_service_instance

    if _llm_service_instance is None:
        _llm_service_instance = GeminiLLMService()

    return _llm_service_instance
