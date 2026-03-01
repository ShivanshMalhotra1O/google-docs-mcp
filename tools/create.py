"""
Tool: create_document
Creates a new Google Doc with optional initial content.
"""


def create_document(docs_service, drive_service, title: str, content: str = "") -> str:
    """
    Create a new Google Doc.

    Args:
        docs_service: Authenticated Google Docs API client
        drive_service: Authenticated Google Drive API client
        title: Title for the new document
        content: Optional initial text content

    Returns:
        Success message with document ID and URL
    """
    # Step 1: Create the document with the given title
    doc = docs_service.documents().create(body={"title": title}).execute()
    doc_id = doc.get("documentId")

    # Step 2: Insert content if provided
    if content:
        requests = [
            {
                "insertText": {
                    "location": {"index": 1},
                    "text": content
                }
            }
        ]
        docs_service.documents().batchUpdate(
            documentId=doc_id,
            body={"requests": requests}
        ).execute()

    doc_url = f"https://docs.google.com/document/d/{doc_id}/edit"

    return (
        f"✅ Document created successfully!\n"
        f"📄 Title: {title}\n"
        f"🔗 ID: {doc_id}\n"
        f"🌐 URL: {doc_url}"
    )