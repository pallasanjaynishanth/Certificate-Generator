
import pymupdf
import pytest

from core.placeholder_detector import (
    detect_placeholders,
    validate_placeholders,
    color_to_hex
)

from core.template_processor import (
    process_template
)


def create_pdf(
    name=True,
    certificate_id=True,
    duplicate=False,
    rotation=0
):

    with pymupdf.open() as document:

        page = document.new_page(
            width=842,
            height=595
        )

        page.insert_text(
            (200, 80),
            "CERTIFICATE OF PARTICIPATION",
            fontsize=24
        )

        if name:

            page.insert_text(
                (300, 250),
                "{{NAME}}",
                fontsize=32,
                fontname="helv",
                color=(0, 0, 1)
            )

        if certificate_id:

            page.insert_text(
                (350, 450),
                "{{ID}}",
                fontsize=12,
                fontname="helv",
                color=(0, 0, 0)
            )

        if duplicate:

            page.insert_text(
                (300, 350),
                "{{NAME}}",
                fontsize=32
            )

        page.set_rotation(rotation)

        return document.tobytes()


def test_both_placeholders():

    result = process_template(
        create_pdf()
    )

    assert len(
        result["advanced_placeholders"][
            "{{NAME}}"
        ]
    ) == 1

    assert len(
        result["advanced_placeholders"][
            "{{ID}}"
        ]
    ) == 1

    assert result["validation"]["ready"]


def test_missing_name():

    result = process_template(
        create_pdf(name=False)
    )

    assert not result["validation"]["ready"]


def test_missing_id():

    result = process_template(
        create_pdf(certificate_id=False)
    )

    assert not result["validation"]["ready"]


def test_duplicate_placeholder():

    result = process_template(
        create_pdf(duplicate=True)
    )

    assert not result["validation"]["ready"]


def test_font_size():

    result = process_template(
        create_pdf()
    )

    details = result[
        "advanced_placeholders"
    ]["{{NAME}}"][0]

    assert details["font_size"] == (
        pytest.approx(32)
    )


def test_font_color():

    result = process_template(
        create_pdf()
    )

    details = result[
        "advanced_placeholders"
    ]["{{NAME}}"][0]

    assert details["font_color"] == "#0000FF"


def test_font_family():

    result = process_template(
        create_pdf()
    )

    details = result[
        "advanced_placeholders"
    ]["{{NAME}}"][0]

    assert details["font"]


def test_baseline():

    result = process_template(
        create_pdf()
    )

    details = result[
        "advanced_placeholders"
    ]["{{NAME}}"][0]

    assert details["baseline"]["y"] == (
        pytest.approx(250)
    )


def test_bounding_box():

    result = process_template(
        create_pdf()
    )

    details = result[
        "advanced_placeholders"
    ]["{{NAME}}"][0]

    assert details["width"] > 0
    assert details["height"] > 0


def test_color_conversion():

    assert color_to_hex(0xFF0000) == (
        "#FF0000"
    )

    assert color_to_hex(0x00FF00) == (
        "#00FF00"
    )


def test_original_pdf_unchanged():

    pdf_bytes = create_pdf()

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as original:

        before = original[0].get_pixmap(
            matrix=pymupdf.Matrix(1.5, 1.5),
            alpha=False
        ).tobytes("png")

    result = process_template(pdf_bytes)

    assert result["preview"] == before

    assert result["detection_preview"] != before


def test_rotated_page():

    result = process_template(
        create_pdf(rotation=90)
    )

    assert not result["validation"]["ready"]


def test_split_placeholder():

    with pymupdf.open() as document:

        page = document.new_page()

        font = pymupdf.Font("helv")

        x = 100
        y = 100
        size = 20

        first = "{{NA"

        page.insert_text(
            (x, y),
            first,
            fontsize=size,
            fontname="helv"
        )

        width = font.text_length(
            first,
            fontsize=size
        )

        page.insert_text(
            (x + width, y),
            "ME}}",
            fontsize=size,
            fontname="helv"
        )

        page.insert_text(
            (100, 200),
            "{{ID}}",
            fontsize=12
        )

        results = detect_placeholders(page)

        assert len(results["{{NAME}}"]) == 1

        assert validate_placeholders(
            results
        )["ready"]


def test_non_searchable_template():

    with pymupdf.open() as document:

        page = document.new_page()

        page.draw_rect(
            pymupdf.Rect(50, 50, 500, 300),
            color=(0, 0, 0)
        )

        result = process_template(
            document.tobytes()
        )

        assert not result["validation"]["ready"]


def test_mixed_formatting():

    with pymupdf.open() as document:

        page = document.new_page()

        font = pymupdf.Font("helv")

        first = "{{NA"
        size = 20

        page.insert_text(
            (100, 100),
            first,
            fontsize=size,
            color=(0, 0, 0)
        )

        width = font.text_length(
            first,
            fontsize=size
        )

        page.insert_text(
            (100 + width, 100),
            "ME}}",
            fontsize=size,
            color=(1, 0, 0)
        )

        page.insert_text(
            (100, 200),
            "{{ID}}",
            fontsize=12
        )

        results = detect_placeholders(page)

        assert len(results["{{NAME}}"]) == 1

        assert results["{{NAME}}"][0][
            "mixed_formatting"
        ]

        assert not validate_placeholders(
            results
        )["ready"]
