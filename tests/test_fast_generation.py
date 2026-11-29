import io
import zipfile

import pandas as pd
import pymupdf
import pytest

from core.font_manager import load_fallback_font

from core.fast_certificate_generator import (
    prepare_certificate_template,
    generate_fast_certificate,
    validate_fast_pdf
)

from core.certificate_generator import (
    generate_certificate
)

from core.bulk_generator import (
    generate_bulk_certificates
)


@pytest.fixture
def template():

    with pymupdf.open() as document:

        page = document.new_page(
            width=842,
            height=595
        )

        page.draw_rect(
            page.rect,
            color=None,
            fill=(0.95, 0.92, 0.85)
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
def prepared(template):

    return prepare_certificate_template(
        template
    )


def extract_text(pdf_bytes):

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        return document[0].get_text()


def create_fast(prepared, configurations):

    return generate_fast_certificate(
        prepared,
        "Sanjay",
        "ARVR011",
        configurations
    )


def test_template_preparation(prepared):

    assert prepared["pdf_bytes"]

    assert "{{NAME}}" in prepared["details"]

    assert "{{ID}}" in prepared["details"]


def test_placeholders_removed(prepared):

    text = extract_text(
        prepared["pdf_bytes"]
    )

    assert "{{NAME}}" not in text

    assert "{{ID}}" not in text


def test_original_text_preserved(prepared):

    assert "CERTIFICATE" in extract_text(
        prepared["pdf_bytes"]
    )


def test_original_template_unchanged(template):

    prepare_certificate_template(template)

    text = extract_text(template)

    assert "{{NAME}}" in text

    assert "{{ID}}" in text


def test_fast_generation(
    prepared, configurations
):

    result = create_fast(
        prepared, configurations
    )

    assert result["validation"]["valid"]

    assert result["filename"] == "Sanjay.pdf"


def test_name_and_id(
    prepared, configurations
):

    result = create_fast(
        prepared, configurations
    )

    text = extract_text(
        result["pdf_bytes"]
    )

    assert "Sanjay" in text

    assert "ARVR011" in text


def test_independent_certificates(
    prepared, configurations
):

    first = generate_fast_certificate(
        prepared,
        "Sanjay",
        "ID001",
        configurations
    )

    second = generate_fast_certificate(
        prepared,
        "Rahul",
        "ID002",
        configurations
    )

    first_text = extract_text(
        first["pdf_bytes"]
    )

    second_text = extract_text(
        second["pdf_bytes"]
    )

    assert "Sanjay" in first_text

    assert "Rahul" not in first_text

    assert "Rahul" in second_text

    assert "Sanjay" not in second_text


def test_original_engine_equivalence(
    template, prepared, configurations
):

    original = generate_certificate(
        template,
        "Sanjay",
        "ARVR011",
        configurations
    )

    fast = create_fast(
        prepared,
        configurations
    )

    assert extract_text(
        original["pdf_bytes"]
    ) == extract_text(
        fast["pdf_bytes"]
    )


def test_visual_equivalence(
    template, prepared, configurations
):

    original = generate_certificate(
        template,
        "Sanjay",
        "ARVR011",
        configurations
    )

    fast = create_fast(
        prepared,
        configurations
    )

    with pymupdf.open(
        stream=original["pdf_bytes"],
        filetype="pdf"
    ) as first:

        with pymupdf.open(
            stream=fast["pdf_bytes"],
            filetype="pdf"
        ) as second:

            p1 = first[0].get_pixmap(
                alpha=False
            )

            p2 = second[0].get_pixmap(
                alpha=False
            )

            assert p1.width == p2.width

            assert p1.height == p2.height

            assert p1.samples == p2.samples


def test_empty_name(
    prepared, configurations
):

    with pytest.raises(ValueError):

        generate_fast_certificate(
            prepared,
            "",
            "ID001",
            configurations
        )


def test_invalid_placeholder_value(
    prepared, configurations
):

    with pytest.raises(ValueError):

        generate_fast_certificate(
            prepared,
            "{{NAME}}",
            "ID001",
            configurations
        )


def test_full_render_validation(
    prepared, configurations
):

    result = generate_fast_certificate(
        prepared,
        "Sanjay",
        "ID001",
        configurations,
        render_check=True
    )

    assert result["validation"]["valid"]


def test_invalid_pdf():

    result = validate_fast_pdf(
        b"invalid pdf",
        "Sanjay",
        "ID001"
    )

    assert not result["valid"]


def test_bulk_performance_metrics(
    template, configurations
):

    data = pd.DataFrame({
        "Participant Name": ["Sanjay", "Rahul"],
        "Certificate ID": ["ID001", "ID002"]
    })

    result = generate_bulk_certificates(
        template,
        data,
        configurations
    )

    assert result["successful_count"] == 2

    assert result["preparation_time"] >= 0

    assert result["generation_time"] >= 0

    assert result["integrity_time"] >= 0

    assert result["certificates_per_second"] > 0


def test_fast_bulk_100(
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

    result = generate_bulk_certificates(
        template,
        data,
        configurations
    )

    assert result["successful_count"] == 100

    assert result["failed_count"] == 0

    with zipfile.ZipFile(
        io.BytesIO(result["zip_bytes"])
    ) as archive:

        assert len(archive.namelist()) == 100

        assert archive.testzip() is None
