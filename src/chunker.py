from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks(pages):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = []

    chunk_number = 0

    for page in pages:

        page_chunks = splitter.split_text(page["text"])

        for chunk in page_chunks:

            chunk_id = (
                f"{page['metadata']['company']}_"
                f"{page['metadata']['year']}_"
                f"{chunk_number:05d}"
            )

            chunks.append({
                "id": chunk_id,
                "text": chunk,
                "metadata": page["metadata"].copy()
            })

            chunk_number += 1

    return chunks