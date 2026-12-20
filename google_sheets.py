import os
import pandas as pd
import voyageai

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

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
    """Shows basic usage of the Sheets API.
    Prints values from a sample spreadsheet.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
    else:
        flow = InstalledAppFlow.from_client_secrets_file(
            "credentials.json", SCOPES
        )
        creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("token.json", "w") as token:
        token.write(creds.to_json())

    try:
        service = build("sheets", "v4", credentials=creds)

        # Call the Sheets API
        sheet = service.spreadsheets()
        wis_result = (
            sheet.values()
            .get(spreadsheetId=SPREADSHEET_ID, range=WIS)
            .execute()
        )
        ihsw_result = (
                    sheet.values()
                    .get(spreadsheetId=SPREADSHEET_ID, range=IHSW)
                    .execute()
                )
        wolves_result = (
                    sheet.values()
                    .get(spreadsheetId=SPREADSHEET_ID, range=WOLVES)
                    .execute()
                )
        
        df = pd.concat([sheets_to_df(wis_result['values']), sheets_to_df(ihsw_result['values']), sheets_to_df(wolves_result['values'])], ignore_index=True)
        chunks = df_to_list(df)

    except HttpError as err:
        print(err)

    except Exception as e:
        print(e)

    voyage_client = voyageai.Client(os.environ.get("VOYAGE_API_KEY"))
    chunk_embedding = voyage_client.embed(chunks, model="voyage-4-lite", input_type="document").embeddings

    return chunk_embedding, df