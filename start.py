# dependencies
import os
import io
from box_sdk_gen import BoxClient, BoxDeveloperTokenAuth
from dotenv import load_dotenv
from pathlib import Path
import pandas as pd

load_dotenv() # loading the .env file that has the token, client ID and client secret. Idk how those are involved yet.

# defining variables here
BOX_DEV_TOKEN = os.getenv("dev_token") # stored in .env
OBERKOTTER_FILE_ID = "420106516240" # this the box folder ID for our main folder that each state is stored 

# main function starts here
def main(token: str):
    auth: BoxDeveloperTokenAuth = BoxDeveloperTokenAuth(token=token)
    client: BoxClient = BoxClient(auth=auth)

    # this is for saving as parquet files
    OUTPUT_DIR = Path("data")
    OUTPUT_DIR.mkdir(exist_ok=True)   # create the folder if it doesn't exist

    items = client.folders.get_folder_items(OBERKOTTER_FILE_ID).entries or []
    subfolders = [item for item in items if item.type.value == "folder"]

    print(f"Found {len(subfolders)} subfolders:")

    dataframes = {} # empty dictionary to store the excel files from each state

    for folder in subfolders: # going through each state folder one by one
        print(folder.id, folder.name)

        # list what's in this state's folder
        contents = client.folders.get_folder_items(folder.id).entries or []

        # keep only Excel files (FOR NOW)
        excel_files = [
            item for item in contents
            if item.type.value == "file"
            and item.name.lower().endswith((".xlsx", ".xlsm", ".xls"))
        ]

        # stop if there isn't exactly one Excel file (FOR NOW - in future maybe just most recent file created?)
        if len(excel_files) != 1:
            print(f"  Expected 1 Excel file, found {len(excel_files)}. Skipping.")
            continue
        excel_file = excel_files[0]

        # download the file's contents
        stream = client.downloads.download_file(excel_file.id)
        file_bytes = stream.read()

        if folder.name == "Kentucky Data": # IN THE FUTURE: we can put this type of change on each state as needed. Kentucky just had some odd nuances so far.
            sheet = "data"   # Kentucky's first sheet is a data dictionary, so i needed to specify the sheet name
            skip = [1]       # row under the headers holds field descriptions

        else:
            sheet = 0        # everyone else: first sheet
            skip = 0

        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet, skiprows=skip)
        dataframes[folder.name] = df #save to dataframe

        # also for parquet file output:

        # Parquet needs one type per column; turn mixed columns into text (IN THE FUTURE: we need to make sure there 
        # is part of the pipeline that will set types per column on purpose so a bad value is caught instead of 
        # quietly turning the whole column into text. This is mostly for "unknown" or null values)

        for col in df.columns:
            if df[col].dtype == "object":
                df[col] = df[col].astype("string")
        out_path = OUTPUT_DIR / f"{folder.name.replace(' ', '_')}.parquet"
        df.to_parquet(out_path, index=False)

        # proof it ran correctly
        print(f"  Saved to {out_path}")
        print(f"  Loaded {excel_file.name}: {df.shape[0]} rows, {df.shape[1]} columns")



    # view the dataframe
    pd.set_option("display.max_columns", None)  # don't hide columns with "..."
    pd.set_option("display.width", 200)

    for state, df in dataframes.items():
        print(f"\n===== {state}: {df.shape[0]} rows, {df.shape[1]} columns =====")
        print(df.dtypes)


if __name__ == '__main__':
    if not BOX_DEV_TOKEN:
        raise SystemExit("dev_token not set — add it to .env and save before running")
    main(BOX_DEV_TOKEN)
