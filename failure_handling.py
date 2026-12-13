import time


class QuotaReachedError(Exception):
    """Gemini reported a quota or rate-limit problem."""


class AIServiceError(Exception):
    """A safe, user-friendly error for an AI service failure."""


def invoke_with_retry(llm, prompt, max_attempts=3):
    """
    Call the model.

    - Stop immediately for quota/rate-limit errors.
    - Retry recognized temporary errors.
    - Show a safe message for other errors.
    """

    temporary_error_names = {
        "ServiceUnavailable",
        "InternalServerError",
        "DeadlineExceeded",
        "TimeoutError",
        "ConnectionError",
        "GoogleTimeoutError",
        "GoogleConnectionError",
    }

    for attempt in range(1, max_attempts + 1):
        try:
            return llm.invoke(prompt)

        except Exception as error:
            error_name = type(error).__name__
            error_text = str(error).lower()

            # Gemini errors may be wrapped by another library,
            # so check the message as well as the exception name.
            is_quota_error = (
                "429" in error_text
                or "resource_exhausted" in error_text
                or error_name in {
                    "ResourceExhausted",
                    "TooManyRequests",
                }
            )

            if is_quota_error:
                raise QuotaReachedError(
                    "Gemini reported a quota or rate limit. "
                    "Wait before trying again and check your "
                    "usage and limits in Google AI Studio."
                ) from None

            is_temporary_error = (
                error_name in temporary_error_names
                or "503" in error_text
                or "502" in error_text
                or "504" in error_text
            )

            if is_temporary_error:
                if attempt < max_attempts:
                    wait_seconds = 2 ** (attempt - 1)
                    time.sleep(wait_seconds)
                    continue

                raise AIServiceError(
                    "The AI service was temporarily unavailable "
                    "after multiple attempts. Please try again later."
                ) from None

            raise AIServiceError(
                "The AI request failed. Check your API key, "
                "model access, internet connection, and settings."
            ) from None