import hashlib
import re

from app.config import CACHE_VERSION, MODEL_NAME, PROMPT_VERSION, SUGGESTION_COUNT, SUGGESTION_POOL_SIZE

# Only spellings that cannot be another word, so "wont" and "ill" are left out.
CONTRACTIONS = {"cant": "can't", "dont": "don't", "didnt": "didn't", "isnt": "isn't", "im": "i'm"}


def normalize_for_cache(text):
    """Give messages that differ only in typing the same cache key.

    Matching by meaning is unsafe here: "before lunch" and "after lunch" score as
    close as two spellings of one message, and would share each other's rewrites.
    """
    text = text.lower().replace("\u2019", "'")
    words = [CONTRACTIONS.get(word, word) for word in text.split()]
    return re.sub(r"[.!\s]+$", "", " ".join(words))


def hash_text(text):

    normalized = normalize_for_cache(text)

    return hashlib.sha256(
        normalized.encode()
    ).hexdigest()


def build_cache_key(text):

    return ":".join([
        "rewrite",
        CACHE_VERSION,
        MODEL_NAME,
        PROMPT_VERSION,
        f"batch{SUGGESTION_COUNT}",
        f"pool{SUGGESTION_POOL_SIZE}",
        hash_text(text),
    ])
