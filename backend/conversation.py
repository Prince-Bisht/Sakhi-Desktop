
import re

from router import classify_task, route_request
from council import run_council
from local_tools import try_local_calculation


GREETINGS = {
    "hi",
    "hello",
    "hey",
    "yo",
    "hii",
    "hiii",
    "namaste",
    "good morning",
    "good evening",
    "kaise ho",
    "kya haal hai"
}


def normalize_message(message):

    return re.sub(
        r"[!?.,]+",
        "",
        message.lower()
    ).strip()


def requires_council(message):

    category = classify_task(message)

    if category in (
        "coding",
        "mathematics",
        "reasoning"
    ):
        return True

    complex_keywords = (
        "detailed analysis",
        "research",
        "verify",
        "proof",
        "complex",
        "evaluate",
        "architecture",
        "training evaluation"
    )

    text = message.lower()

    return any(
        keyword in text
        for keyword in complex_keywords
    )


def build_personality_prompt(
    message,
    assistant_name,
    language
):

    return (
        f"You are {assistant_name}, "
        "a friendly personal AI assistant.\n"
        f"Preferred response language: {language}.\n"
        "Respond naturally, clearly and accurately.\n"
        "Keep casual conversations concise.\n"
        "Explain technical concepts when needed.\n"
        "Do not invent facts or capabilities.\n"
        "Do not unnecessarily mention internal "
        "routing or voting details.\n"
        "Be truthful if asked about your "
        "underlying AI models.\n\n"
        f"User message:\n{message}"
    )


def local_greeting(language):

    if language == "Hindi":
        answer = "नमस्ते! कैसे हो? आज क्या करें?"

    elif language == "English":
        answer = "Hey! How are you? What shall we do today?"

    else:
        answer = "Hey! Kaise ho? Aaj kya karein?"

    return {
        "success": True,
        "provider": "Sakhi Local",
        "model": "local-conversation",
        "answer": answer,
        "local_execution": True,
        "council_bypassed": True,
        "execution_mode": "local",
        "usage": {
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0
        }
    }


def handle_conversation(
    message,
    assistant_name="Sakhi",
    language="Hinglish"
):

    message = message.strip()

    if not message:

        return {
            "success": False,
            "error": "Message cannot be empty"
        }

    # Local arithmetic
    calculation = try_local_calculation(message)

    if calculation is not None:

        calculation["execution_mode"] = "local"
        calculation["council_bypassed"] = True

        return calculation

    # Local greetings
    normalized = normalize_message(message)

    if normalized in GREETINGS:

        return local_greeting(language)

    # Sakhi personality
    prompt = build_personality_prompt(
        message,
        assistant_name,
        language
    )

    # Complex tasks
    if requires_council(message):

        result = run_council(prompt)

        result["execution_mode"] = "council"

        return result

    # Normal conversation
    result = route_request(prompt)

    result["execution_mode"] = "direct"
    result["council_bypassed"] = True

    return result
