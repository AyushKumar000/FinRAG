import re


def validate_citations(answer, number_of_sources):

    citations = re.findall(
        r"\[Source\s+(\d+)\]",
        answer
    )

    invalid = []

    for citation in citations:

        source_number = int(citation)

        if source_number < 1 or source_number > number_of_sources:
            invalid.append(source_number)

    return {
        "valid": len(invalid) == 0,
        "citations": [int(c) for c in citations],
        "invalid": invalid
    }