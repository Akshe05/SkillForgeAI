
from django.conf import settings
from google import genai


def generate_ai_response(prompt):
    """
    Generate a complete educational response using Gemini.
    """

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is not configured.")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config={
            "system_instruction": (
                "You are SkillForge AI, a supportive learning assistant. "
                "Give accurate, practical, beginner-friendly educational guidance. "
                "Always finish your sentences and never leave a response incomplete."
            ),
            "temperature": 0.4,
            "max_output_tokens": 500,
        },
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    # Check why Gemini stopped generating
    if response.candidates:
        finish_reason = str(response.candidates[0].finish_reason)

        if "MAX_TOKENS" in finish_reason:
            raise ValueError("Gemini stopped because it reached the token limit.")

    result = response.text.strip()

    # Reject responses that appear to end mid-sentence
    if result[-1] not in ".!?":
        raise ValueError("Gemini returned an incomplete response.")

    return result