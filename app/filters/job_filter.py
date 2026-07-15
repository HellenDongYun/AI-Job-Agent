from app.config import (
    JUNIOR_INCLUDE_TERMS,
    SENIOR_EXCLUDE_TERMS,
)


def contains_any_term(
    text: str | None,
    terms: list[str],
) -> bool:
    """
    Return True when text contains at least one supplied term.

    Matching is case-insensitive.
    """
    if not text:
        return False

    normalized_text = text.lower()

    return any(
        term.lower() in normalized_text
        for term in terms
    )


def is_suitable_junior_job(
    title: str,
    description: str = "",
) -> bool:
    """
    Decide whether a job is suitable for a junior,
    graduate, intern or early-career applicant.

    Rules:
    1. Reject titles that explicitly contain senior-level terms.
    2. Accept titles that contain junior-level terms.
    3. Otherwise inspect the complete job description.
    """
    if contains_any_term(
        title,
        SENIOR_EXCLUDE_TERMS,
    ):
        return False

    if contains_any_term(
        title,
        JUNIOR_INCLUDE_TERMS,
    ):
        return True

    if contains_any_term(
        description,
        JUNIOR_INCLUDE_TERMS,
    ):
        return True

    return False
