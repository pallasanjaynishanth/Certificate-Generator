
from io import BytesIO
import pandas as pd
import pytest

from core.excel_processor import (
    read_participants,
    detect_columns,
    validate_participants
)


def make_data(names, ids):

    return pd.DataFrame({
        "Participant Name": names,
        "Certificate ID": ids
    })


def validate(df):

    return validate_participants(
        df,
        "Participant Name",
        "Certificate ID"
    )


def test_valid_participants():

    df = make_data(
        ["Sanjay", "Rahul"],
        ["arvr011", "arvr012"]
    )

    result = validate(df)

    assert result["valid"] == 2
    assert result["invalid"] == 0
    assert result["ready"] is True


def test_missing_name():

    df = make_data(
        ["", "Rahul"],
        ["arvr011", "arvr012"]
    )

    result = validate(df)

    assert result["missing_names"] == 1
    assert result["ready"] is False


def test_missing_id():

    df = make_data(
        ["Sanjay", "Rahul"],
        ["arvr011", ""]
    )

    result = validate(df)

    assert result["missing_ids"] == 1
    assert result["ready"] is False


def test_duplicate_ids():

    df = make_data(
        ["Sanjay", "Rahul"],
        ["arvr011", "ARVR011"]
    )

    result = validate(df)

    assert result["duplicate_ids"] == 2
    assert result["ready"] is False


def test_duplicate_names():

    df = make_data(
        ["Sanjay", "Sanjay"],
        ["arvr011", "arvr012"]
    )

    result = validate(df)

    assert result["duplicate_names"] == 2
    assert result["ready"] is True


def test_leading_zeros():

    buffer = BytesIO()

    df = make_data(
        ["Sanjay"],
        ["0011"]
    )

    df.to_excel(
        buffer,
        index=False,
        engine="openpyxl"
    )

    loaded = read_participants(
        buffer.getvalue(),
        "sample.xlsx"
    )

    assert loaded.loc[
        0, "Certificate ID"
    ] == "0011"


def test_column_detection():

    df = pd.DataFrame({
        "Student Name": ["Sanjay"],
        "Certificate_ID": ["arvr011"]
    })

    name, certificate_id = detect_columns(df)

    assert name == "Student Name"
    assert certificate_id == "Certificate_ID"


def test_csv_processing():

    content = (
        "Participant Name,Certificate ID\n"
        "Sanjay,arvr011\n"
    ).encode("utf-8")

    df = read_participants(
        content,
        "participants.csv"
    )

    assert len(df) == 1

    assert df.loc[
        0, "Certificate ID"
    ] == "arvr011"


def test_empty_file():

    content = (
        "Participant Name,Certificate ID\n"
    ).encode("utf-8")

    with pytest.raises(ValueError):

        read_participants(
            content,
            "empty.csv"
        )


def test_unicode_names():

    df = make_data(
        ["సంజయ్", "José"],
        ["arvr011", "arvr012"]
    )

    result = validate(df)

    assert result["valid"] == 2


def test_100_participants():

    df = make_data(
        [
            f"Student {i}"
            for i in range(1, 101)
        ],
        [
            f"arvr{i:03d}"
            for i in range(1, 101)
        ]
    )

    result = validate(df)

    assert result["total"] == 100
    assert result["valid"] == 100
    assert result["ready"] is True
