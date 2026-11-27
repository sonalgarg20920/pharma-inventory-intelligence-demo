import os
import glob
import base64

import streamlit as st

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]


def get_cloud_credentials():

    creds = Credentials(
        token=None,
        refresh_token=st.secrets["gmail"]["refresh_token"],
        token_uri=st.secrets["gmail"]["token_uri"],
        client_id=st.secrets["gmail"]["client_id"],
        client_secret=st.secrets["gmail"]["client_secret"],
        scopes=SCOPES
    )


    creds.refresh(Request())

    return creds


def get_local_credentials():

    creds = None

    if os.path.exists("token.json"):

        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    if not creds or not creds.valid:

        if (
            creds
            and creds.expired
            and creds.refresh_token
        ):

            creds.refresh(
                Request()
            )

        else:

            client_secret_files = glob.glob(
                "client_secret*.json"
            )

            if not client_secret_files:

                raise Exception(
                    "client_secret JSON file not found."
                )

            flow = (
                InstalledAppFlow
                .from_client_secrets_file(
                    client_secret_files[0],
                    SCOPES
                )
            )

            creds = flow.run_local_server(
                port=8081,
                prompt="consent"
            )

        with open(
            "token.json",
            "w"
        ) as token:

            token.write(
                creds.to_json()
            )

    return creds


def get_credentials():

    try:
        if (
            "gmail" in st.secrets
            and st.secrets["gmail"]["refresh_token"]
        ):
            
            return get_cloud_credentials()

    except Exception as e:
        st.error(f"Cloud credentials failed: {type(e).__name__}: {e}")
        raise

    
    return get_local_credentials()


def download_latest_stock():

    creds = get_credentials()

    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    results = (
        service.users()
        .messages()
        .list(
            userId="me",
            q='subject:"Stock Detail"',
            maxResults=1
        )
        .execute()
    )

    messages = results.get(
        "messages",
        []
    )

    if not messages:

        raise Exception(
            "No Stock Detail email found."
        )

    msg_id = messages[0]["id"]

    msg = (
        service.users()
        .messages()
        .get(
            userId="me",
            id=msg_id
        )
        .execute()
    )

    subject = "Unknown"
    email_date = "Unknown"

    for header in msg["payload"]["headers"]:

        if header["name"] == "Subject":
            subject = header["value"]

        if header["name"] == "Date":
            email_date = header["value"]

    for part in msg["payload"].get(
        "parts",
        []
    ):

        filename = part.get(
            "filename"
        )

        if filename:

            attachment_id = (
                part["body"]
                ["attachmentId"]
            )

            attachment = (
                service.users()
                .messages()
                .attachments()
                .get(
                    userId="me",
                    messageId=msg_id,
                    id=attachment_id
                )
                .execute()
            )

            file_data = (
                base64.urlsafe_b64decode(
                    attachment["data"]
                )
            )

            output_file = (
                "latest_stock.xls"
            )

            with open(
                output_file,
                "wb"
            ) as f:

                f.write(file_data)

            return {
                "file_path": output_file,
                "subject": subject,
                "email_date": email_date,
                "attachment_name": filename
            }

    raise Exception(
        "No attachment found."
    )


if __name__ == "__main__":
    print("Testing Gmail credentials...")

    creds = get_local_credentials()

    print("Authenticated successfully!")

    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    profile = service.users().getProfile(userId="me").execute()

    print(profile)