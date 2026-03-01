"""
Tool: list_documents & search_documents
List recent docs or search Google Drive for documents.
"""


def format_file_list(files: list) -> str:
    """Format a list of Drive files into a readable string."""
    if not files:
        return "No documents found."

    lines = []
    for i, f in enumerate(files, 1):
        doc_id = f.get("id")
        name = f.get("name", "Untitled")
        modified = f.get("modifiedTime", "Unknown")[:10]  # Just the date
        url = f"https://docs.google.com/document/d/{doc_id}/edit"
        lines.append(f"{i}. 📄 {name}\n   🔗 ID: {doc_id}\n   📅 Modified: {modified}\n   🌐 {url}")

    return "\n\n".join(lines)


def list_documents(drive_service, max_results: int = 10) -> str:
    """
    List recent Google Docs in Google Drive.

    Args:
        drive_service: Authenticated Google Drive API client
        max_results: How many documents to return

    Returns:
        Formatted list of documents
    """
    max_results = min(max_results, 50)  # Cap at 50

    results = drive_service.files().list(
        q="mimeType='application/vnd.google-apps.document' and trashed=false",
        pageSize=max_results,
        fields="files(id, name, modifiedTime)",
        orderBy="modifiedTime desc"
    ).execute()

    files = results.get("files", [])

    return (
        f"📂 Found {len(files)} document(s):\n\n"
        + format_file_list(files)
    )


def search_documents(drive_service, query: str, max_results: int = 10) -> str:
    """
    Search Google Docs by name or content.

    Args:
        drive_service: Authenticated Google Drive API client
        query: Search term
        max_results: How many results to return

    Returns:
        Formatted list of matching documents
    """
    max_results = min(max_results, 50)

    # Search by file name and full text content
    search_query = (
        f"mimeType='application/vnd.google-apps.document' "
        f"and trashed=false "
        f"and (name contains '{query}' or fullText contains '{query}')"
    )

    results = drive_service.files().list(
        q=search_query,
        pageSize=max_results,
        fields="files(id, name, modifiedTime)",
        orderBy="modifiedTime desc"
    ).execute()

    files = results.get("files", [])

    return (
        f"🔍 Search results for '{query}': {len(files)} document(s) found\n\n"
        + format_file_list(files)
    )