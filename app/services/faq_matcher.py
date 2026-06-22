import re
from difflib import SequenceMatcher


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text


def token_overlap_score(customer_message: str, faq_question: str) -> float:
    customer_tokens = set(normalize_text(customer_message).split())
    faq_tokens = set(normalize_text(faq_question).split())

    if not customer_tokens or not faq_tokens:
        return 0.0

    overlap = customer_tokens.intersection(faq_tokens)

    return len(overlap) / max(len(faq_tokens), 1)


def similarity_score(customer_message: str, faq_question: str) -> float:
    customer_message = normalize_text(customer_message)
    faq_question = normalize_text(faq_question)

    if not customer_message or not faq_question:
        return 0.0

    return SequenceMatcher(None, customer_message, faq_question).ratio()


def find_best_faq_match(customer_message: str, faqs: list):
    best_faq = None
    best_score = 0.0

    for faq in faqs:
        text_similarity = similarity_score(customer_message, faq.question)
        token_score = token_overlap_score(customer_message, faq.question)

        final_score = (0.6 * text_similarity) + (0.4 * token_score)

        if final_score > best_score:
            best_score = final_score
            best_faq = faq

    return best_faq, round(best_score, 2)