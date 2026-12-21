import os
import pandas as pd
import voyageai

from google.oauth2 import service_account
from pathlib import Path
from google.auth.transport.requests import AuthorizedSession

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

# The ID and range of a sample spreadsheet.
SPREADSHEET_ID = "1MVBdoGktYYQzEIFT75x8aJCtUXM_isQqlhmzKHdIsk8"
WIS = "wis"
IHSW = "ihsw"
WOLVES = "wolves"

def sheets_to_df(sheet):
    df = pd.DataFrame(sheet)
    df.columns = df.iloc[0]
    df = df.drop(0)

    return df

def df_to_list(df):
    chunks = []

    for index, row in df.iterrows():
        chunk = f'Topic: "{row['topic']}", Title: "{row['title']}", Information: "{row['information']}", Source: "{row['source']}"'
        chunks.append(chunk)

    return chunks

def get_google_sheets_data():
    creds = service_account.Credentials.from_service_account_file(
        Path(__file__).resolve().parent / "credentials.json",
        scopes=SCOPES
    )

    url = (
        f"https://sheets.googleapis.com/v4/spreadsheets/"
        f"{SPREADSHEET_ID}/values:batchGet"
    )

    with AuthorizedSession(creds) as session:
        response = session.get(
            url,
            params={"ranges": [WIS, IHSW, WOLVES]},
            timeout=30
        )
        response.raise_for_status()
        results = response.json()["valueRanges"]

    df = pd.concat(
        [sheets_to_df(result["values"]) for result in results],
        ignore_index=True
    )

    chunks = df_to_list(df)

    voyage_client = voyageai.Client(
        os.environ.get("VOYAGE_API_KEY")
    )

    chunk_embedding = voyage_client.embed(
        chunks,
        model="voyage-4-lite",
        input_type="document"
    ).embeddings

    return chunk_embedding, df
