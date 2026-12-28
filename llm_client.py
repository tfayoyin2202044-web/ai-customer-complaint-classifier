import logging
import os
import random
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import (
    OpenAI,
    RateLimitError,
    APITimeoutError,
    APIConnectionError,
    InternalServerError,
)

# Load environment variables.
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found. Add it to the project's .env file."
    )

# Configure logging.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)

# Connect to Groq.
client = OpenAI(
    api_key=api_key,
    base_url="https://api.groq.com/openai/v1",
    timeout=30.0,
    max_retries=0,
)

MODEL = "openai/gpt-oss-20b"
MAX_ATTEMPTS = 3

RETRYABLE_ERRORS = (
    RateLimitError,
    APITimeoutError,
    APIConnectionError,
    InternalServerError,
)


def ask_ai(prompt: str) -> str | None:
    """Send a prompt to Groq and return the model's response."""

    for attempt in range(1, MAX_ATTEMPTS + 1):
        start_time = time.perf_counter()

        try:
            logger.info(
                "Starting AI request. Model: %s. Attempt: %s",
                MODEL,
                attempt,
            )

            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                temperature=0.2,
            )

            duration = time.perf_counter() - start_time

            logger.info(
                "AI request successful. Latency: %.2f seconds",
                duration,
            )

            if response.usage:
                logger.info(
                    "Input tokens: %s | Output tokens: %s",
                    response.usage.prompt_tokens,
                    response.usage.completion_tokens,
                )

            return response.choices[0].message.content

        except RETRYABLE_ERRORS as error:
            duration = time.perf_counter() - start_time

            logger.warning(
                "Temporary AI error on attempt %s: %s. "
                "Time elapsed: %.2f seconds",
                attempt,
                type(error).__name__,
                duration,
            )

            if attempt < MAX_ATTEMPTS:

                # Exponential backoff with jitter.
                wait_time = (2 ** attempt) + random.uniform(0, 1)

                logger.info(
                    "Retrying in %.2f seconds...",
                    wait_time,
                )

                time.sleep(wait_time)

        except Exception:
            logger.exception(
                "Non-retryable error during AI request."
            )
            return None

    logger.error("All AI request attempts failed.")
    return None