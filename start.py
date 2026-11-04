# dependencies
import os
import io
from box_sdk_gen import BoxClient, BoxDeveloperTokenAuth
from dotenv import load_dotenv
from pathlib import Path
import pandas as pd

load_dotenv(override=True) # override=True so a freshly pasted token in .env wins over an old one VS Code already put in the terminal. Loading the .env file that has the token, client ID and client secret. Idk how those are involved yet.

# defining variables here
BOX_DEV_TOKEN = os.getenv("dev_token") # stored in .env
OBERKOTTER_FILE_ID = "420106516240" # this the box folder ID for our main folder that each state is stored
CROSSWALK_PATH = Path(__file__).parent / "column_mapping.csv" # standardize the columns

# main function starts here
def main(token: str):
    auth: BoxDeveloperTokenAuth = BoxDeveloperTokenAuth(token=token)
    client: BoxClient = BoxClient(auth=auth)

    # this is for saving as parquet files
    OUTPUT_DIR = Path("data")
    OUTPUT_DIR.mkdir(exist_ok=True)   # create the folder if it doesn't exist

    # Load the mapping csv file
    mapping = pd.read_csv("column_mapping.csv", encoding="utf-8-sig", dtype=str)
    # print(mapping.shape) # verification print statements
    # print(mapping.columns.tolist())


    items = client.folders.get_folder_items(OBERKOTTER_FILE_ID).entries or []
    subfolders = [item for item in items if item.type.value == "folder"]

    print(f"Found {len(subfolders)} subfolders:")

    dataframes = {} # empty dictionary to store the excel files from each state

    for folder in subfolders: # going through each state folder one by one
        print(folder.id, folder.name)

        # Matching each box folder to it's mapped column names
        state = folder.name.removesuffix(" Data")  # "Kentucky Data" -> "Kentucky" so that they match
        if state not in mapping.columns or mapping[state].isna().all():
            print(f"  No column mapping for {state} yet. Skipping.") # this line prevents a parquet file being created for the states that have not been mapped. 
            # TODO perhaps later we change this so we can still see the aggregated past data currently found in the idaho file.
            continue
        state_map = mapping[["strd_column", "type", state]].dropna(subset=[state])

        # list what's in this state's folder
        contents = client.folders.get_folder_items(folder.id).entries or []

        # keep only Excel files (FOR NOW)
        excel_files = [
            item for item in contents
            if item.type.value == "file"
            and item.name.lower().endswith((".xlsx", ".xlsm", ".xls"))
        ]

        # stop if there isn't exactly one Excel file (FOR NOW - TODO in future maybe just most recent file created?)
        if len(excel_files) != 1:
            print(f"  Expected 1 Excel file, found {len(excel_files)}. Skipping.")
            continue
        excel_file = excel_files[0]

        # download the file's contents
        stream = client.downloads.download_file(excel_file.id)
        file_bytes = stream.read()

        if folder.name == "Kentucky Data": # TODO IN THE FUTURE: we can put this type of change on each state as needed. Kentucky just had some odd nuances so far.
            sheet = "data"   # Kentucky's first sheet is a data dictionary, so i needed to specify the sheet name
            skip = [1]       # row under the headers holds field descriptions
        elif folder.name == "Arkansas Data":
            sheet = 0   
            skip = [1,2]       # 2 rows under the headers holds field descriptions

        else:
            sheet = 0        # everyone else: default first sheet
            skip = 0

        df = pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet, skiprows=skip)

        # standardize the column names across documents
        rename_map = dict(zip(state_map[state], state_map["strd_column"]))  # {"IID": "unique_id", "IDOB": "child_dob", ...}

        missing = [col for col in rename_map if col not in df.columns]
        if missing:
            print(f"  WARNING: in the mapping but not in the file: {missing}")

        df = df.rename(columns=rename_map)
        df = df.reindex(columns=mapping["strd_column"].tolist())

        # setting the column type to prepare for the parquet conversion.
        for _, row in mapping.iterrows():
            col, col_type = row["strd_column"], row["type"]
            values = df[col]

            # for text values: trim extra spaces and treat empty cells as missing
            if not (pd.api.types.is_numeric_dtype(values) or pd.api.types.is_datetime64_any_dtype(values)):
                values = values.astype("string").str.strip().replace("", pd.NA)

            if col_type == "date":
                converted = pd.to_datetime(values, errors="coerce")
            elif col_type == "int":
                converted = pd.to_numeric(values, errors="coerce").astype("Int64")  # capital I allows blanks
            else:
                converted = values

            # had a value before, blank now = it couldn't be converted
            bad = converted.isna() & values.notna()
            if bad.any():
                print(f"  WARNING: {col}: {bad.sum()} value(s) couldn't be read as {col_type}: {values[bad].unique().tolist()[:5]}")

            df[col] = converted



        dataframes[folder.name] = df #save to dataframe

        # TODO DECIDE LATER whether or not to add a state column and combine all the states into one dataframe. 
        # At this point we are not sure if we will be doing cross-state comparisons. For now, we will leave them separated.

        # convert to parquet file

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
