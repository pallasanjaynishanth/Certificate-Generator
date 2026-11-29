import io
import zipfile

import pandas as pd
import pymupdf
import pytest

from core.font_manager import load_fallback_font

from core.bulk_generator import (
    generate_bulk_certificates,
    validate_bulk_input
)


@pytest.fixture
def template():

    with pymupdf.open() as document:

        page = document.new_page(
            width=842,
            height=595
        )

        page.insert_text(
            (250, 100),
            "CERTIFICATE",
            fontsize=30
        )

        page.insert_text(
            (300, 250),
            "{{NAME}}",
            fontsize=36
        )

        page.insert_text(
            (140, 500),
            "{{ID}}",
            fontsize=12
        )

        return document.tobytes()


@pytest.fixture
def configurations():

    return {
        "{{NAME}}": {
            "font_info": load_fallback_font(),
            "left": 100,
            "right": 742,
            "alignment": "center",
            "min_size": 8
        },
        "{{ID}}": {
            "font_info": load_fallback_font(),
            "left": 140,
            "right": 350,
            "alignment": "left",
            "min_size": 8
        }
    }


@pytest.fixture
def participants():

    return pd.DataFrame({
        "Participant Name": [
            "Sanjay",
            "Rahul",
            "Priya"
        ],
        "Certificate ID": [
            "ARVR011",
            "ARVR012",
            "ARVR013"
        ]
    })


def run_bulk(
    template,
    participants,
    configurations
):

    return generate_bulk_certificates(
        template,
        participants,
        configurations
    )


def test_bulk_generation(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    assert result["successful_count"] == 3


def test_total_count(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    assert result["total"] == 3


def test_zero_failures(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    assert result["failed_count"] == 0


def test_success_rate(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    assert result["success_rate"] == 100


def test_zip_creation(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    assert zipfile.is_zipfile(
        io.BytesIO(result["zip_bytes"])
    )


def test_zip_file_count(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    with zipfile.ZipFile(
        io.BytesIO(result["zip_bytes"])
    ) as archive:

        assert len(archive.namelist()) == 3


def test_zip_filenames(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    with zipfile.ZipFile(
        io.BytesIO(result["zip_bytes"])
    ) as archive:

        assert set(archive.namelist()) == {
            "Sanjay.pdf",
            "Rahul.pdf",
            "Priya.pdf"
        }


def test_pdf_content(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    with zipfile.ZipFile(
        io.BytesIO(result["zip_bytes"])
    ) as archive:

        pdf_bytes = archive.read(
            "Sanjay.pdf"
        )

        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            text = document[0].get_text()

            assert "Sanjay" in text

            assert "ARVR011" in text


def test_duplicate_names(
    template, configurations
):

    data = pd.DataFrame({
        "Participant Name": [
            "Sanjay",
            "Sanjay"
        ],
        "Certificate ID": [
            "ID001",
            "ID002"
        ]
    })

    result = run_bulk(
        template, data, configurations
    )

    with zipfile.ZipFile(
        io.BytesIO(result["zip_bytes"])
    ) as archive:

        assert set(archive.namelist()) == {
            "Sanjay.pdf",
            "Sanjay_2.pdf"
        }


def test_duplicate_ids():

    data = pd.DataFrame({
        "Participant Name": [
            "Sanjay",
            "Rahul"
        ],
        "Certificate ID": [
            "ID001",
            "id001"
        ]
    })

    with pytest.raises(ValueError):

        validate_bulk_input(data)


def test_empty_data():

    with pytest.raises(ValueError):

        validate_bulk_input(
            pd.DataFrame()
        )


def test_missing_columns():

    data = pd.DataFrame({
        "Name": ["Sanjay"]
    })

    with pytest.raises(ValueError):

        validate_bulk_input(data)


def test_missing_name():

    data = pd.DataFrame({
        "Participant Name": [""],
        "Certificate ID": ["ID001"]
    })

    with pytest.raises(ValueError):

        validate_bulk_input(data)


def test_missing_id():

    data = pd.DataFrame({
        "Participant Name": ["Sanjay"],
        "Certificate ID": [""]
    })

    with pytest.raises(ValueError):

        validate_bulk_input(data)


def test_progress_callback(
    template, participants, configurations
):

    calls = []

    def callback(
        completed,
        total,
        participant
    ):

        calls.append(
            (completed, total, participant)
        )

    generate_bulk_certificates(
        template,
        participants,
        configurations,
        progress_callback=callback
    )

    assert len(calls) == 3

    assert calls[-1][0] == 3

    assert calls[-1][1] == 3


def test_zip_integrity(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    with zipfile.ZipFile(
        io.BytesIO(result["zip_bytes"])
    ) as archive:

        assert archive.testzip() is None


def test_performance_metrics(
    template, participants, configurations
):

    result = run_bulk(
        template, participants, configurations
    )

    assert result["elapsed_time"] >= 0

    assert result["average_time"] >= 0


def test_partial_failure(
    template, configurations
):

    data = pd.DataFrame({
        "Participant Name": [
            "Sanjay",
            "{{NAME}}",
            "Rahul"
        ],
        "Certificate ID": [
            "ID001",
            "ID002",
            "ID003"
        ]
    })

    result = run_bulk(
        template, data, configurations
    )

    assert result["successful_count"] == 2

    assert result["failed_count"] == 1

    assert not result["complete"]


def test_all_failed(
    template, configurations
):

    data = pd.DataFrame({
        "Participant Name": [
            "{{NAME}}"
        ],
        "Certificate ID": [
            "ID001"
        ]
    })

    result = run_bulk(
        template, data, configurations
    )

    assert result["successful_count"] == 0

    assert result["failed_count"] == 1

    assert result["zip_bytes"] is None


def test_100_participants(
    template, configurations
):

    data = pd.DataFrame({
        "Participant Name": [
            f"Participant {i}"
            for i in range(100)
        ],
        "Certificate ID": [
            f"ID{i:04d}"
            for i in range(100)
        ]
    })

    result = run_bulk(
        template, data, configurations
    )

    assert result["successful_count"] == 100

    assert result["failed_count"] == 0

    with zipfile.ZipFile(
        io.BytesIO(result["zip_bytes"])
    ) as archive:

        assert len(archive.namelist()) == 100
