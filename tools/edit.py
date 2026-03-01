"""
Tool: edit_document
Appends or replaces content in an existing Google Doc.
"""

from tools.read import extract_doc_id


def get_document_length(docs_service, doc_id: str) -> int:
    """Returns the current end index of the document body."""
    doc = docs_service.documents().get(documentId=doc_id).execute()
    content = doc.get("body", {}).get("content", [])
    if content:
        return content[-1].get("endIndex", 1) - 1
    return 1


def edit_document(docs_service, document_id: str, content: str, mode: str = "append") -> str:
    """
    Edit an existing Google Doc by appending or replacing content.

    Args:
        docs_service: Authenticated Google Docs API client
        document_id: Document ID or full Google Docs URL
        content: Text content to insert
        mode: 'append' to add at end, 'replace' to clear and rewrite

    Returns:
        Success message
    """
    doc_id = extract_doc_id(document_id)
    requests = []

    if mode == "replace":
        # Get current document length to delete everything
        doc_length = get_document_length(docs_service, doc_id)

        if doc_length > 1:
            requests.append({
                "deleteContentRange": {
                    "range": {
                        "startIndex": 1,
                        "endIndex": doc_length
                    }
                }
            })

        requests.append({
            "insertText": {
                "location": {"index": 1},
                "text": content
            }
        })

    else:  # append (default)
        doc_length = get_document_length(docs_service, doc_id)

        # Add a newline before appended content if document isn't empty
        insert_text = f"\n{content}" if doc_length > 1 else content

        requests.append({
            "insertText": {
                "location": {"index": doc_length},
                "text": insert_text
            }
        })

    docs_service.documents().batchUpdate(
        documentId=doc_id,
        body={"requests": requests}
    ).execute()

    action = "replaced" if mode == "replace" else "appended to"
    doc_url = f"https://docs.google.com/document/d/{doc_id}/edit"

    return (
        f"✅ Document {action} successfully!\n"
        f"🔗 ID: {doc_id}\n"
        f"🌐 URL: {doc_url}"
    )