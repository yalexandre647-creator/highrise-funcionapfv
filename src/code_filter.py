import re


CODE_PATTERN = re.compile(
    r"^[A-Z0-9][A-Z0-9_-]{4,79}$"
)

INSTRUCTION_PATTERN = re.compile(
    r"\b(?:claim|redeem|use|using|enter|grab)\b"
    r"[\s\S]{0,180}?"
    r"\b(?:promo\s+)?code\b",
    re.IGNORECASE
)


def extract_code(text):

    if not isinstance(text, str):
        return None

    text = text.strip()

    if not text:
        return None

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    for index in range(len(lines) - 1, -1, -1):

        candidate = lines[index]

        if not CODE_PATTERN.fullmatch(candidate):
            continue

        previous_text = "\n".join(lines[:index])

        if INSTRUCTION_PATTERN.search(previous_text):
            return candidate

    return None
