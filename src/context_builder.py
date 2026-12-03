def build_context(results):

    context_parts = []

    for i, result in enumerate(results, start=1):

        chunk = result["chunk"]

        metadata = chunk["metadata"]

        context_parts.append(
            f"""
SOURCE {i}

Company: {metadata["company"]}
Document: {metadata["document_type"]}
Year: {metadata["year"]}
Section: {metadata["section"]}
Page: {metadata["page"]}
Chunk ID: {chunk["id"]}
Source URL: {metadata.get("source_url", "N/A")}

Text:
{chunk["text"]}
"""
        )

    return "\n\n".join(context_parts)