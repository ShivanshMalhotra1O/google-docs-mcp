"""
Google Authentication
Uses Service Account for authentication - no browser needed.
Perfect for remote/server deployments.
"""

import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build

# Load .env file
load_dotenv()

# Scopes required for Docs + Drive operations
SCOPES = [
    "https://www.googleapis.com/auth/documents",
    "https://www.googleapis.com/auth/drive"
]


def get_google_services():
    """
    Authenticate using Service Account and return (docs_service, drive_service).
    Supports two modes:
      1. Local: reads from service-account.json file (path in .env)
      2. Remote: reads from SERVICE_ACCOUNT_JSON env variable (Railway/Render)
    """

    # MODE 1: Remote deployment - credentials stored as env variable
    service_account_json = os.getenv("SERVICE_ACCOUNT_JSON")
    if service_account_json:
        # Parse the JSON string from environment variable
        service_account_info = json.loads(service_account_json)
        creds = service_account.Credentials.from_service_account_info(
            service_account_info,
            scopes=SCOPES
        )

    # MODE 2: Local development - credentials stored as file
    else:
        service_account_path = os.getenv(
            "GOOGLE_SERVICE_ACCOUNT_PATH",
            "./service-account.json"
        )
        path = Path(service_account_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Service account file not found at {path}\n"
                "Please either:\n"
                "  - Set GOOGLE_SERVICE_ACCOUNT_PATH in your .env file\n"
                "  - Or set SERVICE_ACCOUNT_JSON environment variable for remote deployment"
            )

        creds = service_account.Credentials.from_service_account_file(
            str(path),
            scopes=SCOPES
        )

    docs_service = build("docs", "v1", credentials=creds)
    drive_service = build("drive", "v3", credentials=creds)

    return docs_service, drive_service