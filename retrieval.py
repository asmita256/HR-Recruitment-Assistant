import re


def retrieve_policy(policy_text, job_description, max_passages=3):
    """
    Find policy passages with words that also appear
    in the job description.
    """

    if not policy_text.strip():
        return []

    # Remove common words that aren't useful for matching.
    common_words = {
        "the", "and", "for", "with", "that", "this",
        "from", "have", "will", "must", "are", "your",
        "our", "their", "has", "was", "but", "not",
        "you", "job", "role", "work", "all", "any",
    }

    # Find useful words in the job description.
    job_words = set(
        re.findall(r"\b[a-z0-9]{2,}\b", job_description.lower())
    ) - common_words

    # Split policy text into passages.
    passages = re.split(
        r"\n+|(?<=[.!?])\s+",
        policy_text,
    )

    scored_passages = []

    for passage in passages:
        passage = passage.strip()

        if not passage:
            continue

        policy_words = set(
            re.findall(r"\b[a-z0-9]{2,}\b", passage.lower())
        )

        matching_words = job_words.intersection(policy_words)
        score = len(matching_words)

        if score > 0:
            scored_passages.append((score, passage))

    # Put passages with the most matching words first.
    scored_passages.sort(key=lambda item: item[0], reverse=True)

    return [
        passage
        for score, passage in scored_passages[:max_passages]
    ]