
from io import BytesIO
import pandas as pd


def get_sheet_names(file_bytes):
    with pd.ExcelFile(
        BytesIO(file_bytes),
        engine="openpyxl"
    ) as workbook:
        return workbook.sheet_names


def read_participants(
    file_bytes,
    filename,
    sheet_name=0
):
    extension = filename.lower().split(".")[-1]

    if extension == "xlsx":
        df = pd.read_excel(
            BytesIO(file_bytes),
            sheet_name=sheet_name,
            dtype=str,
            keep_default_na=False,
            engine="openpyxl"
        )

    elif extension == "csv":
        df = pd.read_csv(
            BytesIO(file_bytes),
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig"
        )

    else:
        raise ValueError("Unsupported file format.")

    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    if df.columns.duplicated().any():
        raise ValueError("Duplicate column headers.")

    for column in df.columns:
        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
        )

    # Remove completely empty rows
    df = df.loc[
        ~(df == "").all(axis=1)
    ].copy()

    if df.empty:
        raise ValueError(
            "The uploaded file contains no participant data."
        )

    return df.reset_index(drop=True)


def detect_columns(df):

    name_aliases = [
        "participantname",
        "studentname",
        "fullname",
        "name",
        "participant",
        "student"
    ]

    id_aliases = [
        "certificateid",
        "certid",
        "certificatenumber",
        "certificateno",
        "id"
    ]

    name_column = None
    id_column = None

    for column in df.columns:

        normalized = "".join(
            char for char in column.lower()
            if char.isalnum()
        )

        if (
            normalized in name_aliases
            and name_column is None
        ):
            name_column = column

        if (
            normalized in id_aliases
            and id_column is None
        ):
            id_column = column

    return name_column, id_column


def validate_participants(
    df,
    name_column,
    id_column
):

    if name_column == id_column:
        raise ValueError(
            "Name and ID columns must be different."
        )

    data = df[
        [name_column, id_column]
    ].copy()

    data.columns = [
        "Participant Name",
        "Certificate ID"
    ]

    data = data.reset_index(drop=True)

    names = data["Participant Name"]
    ids = data["Certificate ID"]

    missing_names = names.eq("")
    missing_ids = ids.eq("")

    duplicate_names = (
        names.str.casefold().duplicated(keep=False)
        & names.ne("")
    )

    duplicate_ids = (
        ids.str.casefold().duplicated(keep=False)
        & ids.ne("")
    )

    invalid_mask = (
        missing_names
        | missing_ids
        | duplicate_ids
    )

    errors = []

    for index in data.index:

        row_errors = []

        if missing_names.loc[index]:
            row_errors.append("Missing participant name")

        if missing_ids.loc[index]:
            row_errors.append("Missing certificate ID")

        if duplicate_ids.loc[index]:
            row_errors.append("Duplicate certificate ID")

        if row_errors:
            errors.append({
                "Record": int(index) + 1,
                "Participant Name": names.loc[index],
                "Certificate ID": ids.loc[index],
                "Error": "; ".join(row_errors)
            })

    valid_data = data.loc[
        ~invalid_mask
    ].reset_index(drop=True)

    return {
        "total": len(data),
        "valid": len(valid_data),
        "invalid": int(invalid_mask.sum()),
        "missing_names": int(missing_names.sum()),
        "missing_ids": int(missing_ids.sum()),
        "duplicate_names": int(duplicate_names.sum()),
        "duplicate_ids": int(duplicate_ids.sum()),
        "errors": errors,
        "all_data": data,
        "valid_data": valid_data,
        "ready": (
            len(data) > 0
            and not invalid_mask.any()
        )
    }
