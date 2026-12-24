import re


WORD_ALIASES = {
    "nam": "naam",
    "name": "naam",
    "ky": "kya",
    "kia": "kya",
    "merko": "mujhe",
    "mereko": "mujhe",
    "bta": "bata",
    "btao": "batao",
    "he": "hai",
    "h": "hai"
}


def normalize_intent(message):

    text = message.lower().strip()

    text = re.sub(r"[^\w\s]", " ", text)

    words = text.split()

    words = [
        WORD_ALIASES.get(word, word)
        for word in words
    ]

    return " ".join(words)


def is_name_recall(message):

    text = normalize_intent(message)

    patterns = [
        r"(?:mera|my) naam kya hai",
        r"kya hai mera naam",
        r"what is my naam",
        r"what s my naam",
        r"do you remember my naam",
        r"(?:mujhe )?mera naam (?:bata|batao)",
        r"(?:bata|batao) mera naam",
        r"tell me my naam",
        r"kya tumhe mera naam yaad hai"
    ]

    return any(
        re.fullmatch(pattern, text)
        for pattern in patterns
    )