"""
Tool: read_document
Reads and returns the text content of a Google Doc.
"""


def extract_doc_id(document_id: str) -> str:
    """Extract doc ID from a full URL if needed."""
    if "docs.google.com" in document_id:
        # URL format: https://docs.google.com/document/d/DOC_ID/edit
        parts = document_id.split("/d/")
        if len(parts) > 1:
            return parts[1].split("/")[0]
    return document_id.strip()


def read_document(docs_service, document_id: str) -> str:
    """
    Read the full text content of a Google Doc.

    Args:
        docs_service: Authenticated Google Docs API client
        document_id: Document ID or full Google Docs URL

    Returns:
        Formatted string with document title and content
    """
    doc_id = extract_doc_id(document_id)

    doc = docs_service.documents().get(documentId=doc_id).execute()

    title = doc.get("title", "Untitled")
    content_blocks = doc.get("body", {}).get("content", [])

    # Extract plain text from the document body
    text_parts = []
    for block in content_blocks:
        paragraph = block.get("paragraph")
        if paragraph:
            for element in paragraph.get("elements", []):
                text_run = element.get("textRun")
                if text_run:
                    text_parts.append(text_run.get("content", ""))

    full_text = "".join(text_parts).strip()

    return (
        f"📄 Document: {title}\n"
        f"🔗 ID: {doc_id}\n"
        f"{'─' * 40}\n"
        f"{full_text}"
    )