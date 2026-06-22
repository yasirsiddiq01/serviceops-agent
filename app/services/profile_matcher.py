import re


def normalize_for_profile(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


PROFILE_FIELDS = {
    "pricing": {
        "keywords": [
            "price",
            "cost",
            "fee",
            "charge",
            "rate",
            "package",
            "payment",
            "pay",
            "10 hour",
            "lesson package",
            "per hour"
        ],
        "label": "Pricing",
        "priority": 5
    },
    "working_hours": {
        "keywords": [
            "working hours",
            "opening hours",
            "hours",
            "open",
            "close",
            "timing",
            "available",
            "saturday",
            "sunday",
            "monday",
            "friday"
        ],
        "label": "Working hours",
        "priority": 4
    },
    "services": {
        "keywords": [
            "service",
            "services",
            "lesson",
            "lessons",
            "manual",
            "automatic",
            "refresher",
            "offer"
        ],
        "label": "Services",
        "priority": 3
    },
    "policies": {
        "keywords": [
            "policy",
            "cancel",
            "cancellation",
            "deposit",
            "late",
            "refund"
        ],
        "label": "Policies",
        "priority": 3
    },
    "address": {
        "keywords": [
            "address",
            "location",
            "where",
            "based"
        ],
        "label": "Address",
        "priority": 2
    }
}


SPECIAL_PAYMENT_TERMS = [
    "installment",
    "installments",
    "instalment",
    "instalments",
    "finance",
    "monthly",
    "after passing"
]


def keyword_matches(message: str, keyword: str) -> bool:
    keyword = normalize_for_profile(keyword)

    if " " in keyword:
        return keyword in message

    message_tokens = set(message.split())
    return keyword in message_tokens


def find_best_profile_answer(customer_message: str, business):
    message = normalize_for_profile(customer_message)

    best_field = None
    best_score = 0.0
    best_value = None
    best_label = None

    for field_name, config in PROFILE_FIELDS.items():
        value = getattr(business, field_name, None)

        if not value:
            continue

        matched_keywords = [
            keyword for keyword in config["keywords"]
            if keyword_matches(message, keyword)
        ]

        if not matched_keywords:
            continue

        keyword_score = min(len(matched_keywords) * 0.12, 0.40)
        priority_score = config["priority"] * 0.01

        score = 0.45 + keyword_score + priority_score

        if score > best_score:
            best_score = score
            best_field = field_name
            best_value = value
            best_label = config["label"]

    if not best_field:
        return None, 0.0, None

    if best_field == "pricing":
        asks_special_payment = any(term in message for term in SPECIAL_PAYMENT_TERMS)
        profile_mentions_special_payment = any(
            term in normalize_for_profile(best_value) for term in SPECIAL_PAYMENT_TERMS
        )

        if asks_special_payment and not profile_mentions_special_payment:
            return None, 0.0, None

    answer = f"{best_label}: {best_value}"

    return answer, round(best_score, 2), best_field