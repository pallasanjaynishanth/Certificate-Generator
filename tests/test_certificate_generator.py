import pytest
import pymupdf

from core.font_manager import load_fallback_font

from core.certificate_generator import (
    generate_certificate,
    validate_generated_pdf,
    create_certificate_preview
)


@pytest.fixture
def template():
    with pymupdf.open() as document:
        page = document.new_page(width=842, height=595)

        page.draw_rect(
            page.rect,
            color=None,
            fill=(0.95, 0.90, 0.80)
        )

        page.insert_text(
            (250, 100), "CERTIFICATE", fontsize=30
        )

        page.insert_text(
            (300, 250), "{{NAME}}",
            fontsize=36, color=(0, 0, 0.5)
        )

        page.insert_text(
            (50, 500), "Certificate ID:", fontsize=12
        )

        page.insert_text(
            (140, 500), "{{ID}}", fontsize=12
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


def generate(template, configurations):
    return generate_certificate(
        template, "Sanjay", "ARVR011", configurations
    )


def extract_text(pdf_bytes):
    with pymupdf.open(
        stream=pdf_bytes, filetype="pdf"
    ) as document:
        return document[0].get_text()


def test_certificate_generation(template, configurations):
    result = generate(template, configurations)
    assert result["pdf_bytes"].startswith(b"%PDF")


def test_participant_name(template, configurations):
    result = generate(template, configurations)
    assert "Sanjay" in extract_text(result["pdf_bytes"])


def test_certificate_id(template, configurations):
    result = generate(template, configurations)
    assert "ARVR011" in extract_text(result["pdf_bytes"])


def test_placeholders_removed(template, configurations):
    result = generate(template, configurations)
    text = extract_text(result["pdf_bytes"])
    assert "{{NAME}}" not in text
    assert "{{ID}}" not in text


def test_original_text_preserved(template, configurations):
    result = generate(template, configurations)
    text = extract_text(result["pdf_bytes"])
    assert "CERTIFICATE" in text
    assert "Certificate ID:" in text


def test_background_preserved(template, configurations):
    result = generate(template, configurations)

    with pymupdf.open(
        stream=template, filetype="pdf"
    ) as original:

        with pymupdf.open(
            stream=result["pdf_bytes"], filetype="pdf"
        ) as generated:

            before = original[0].get_pixmap()
            after = generated[0].get_pixmap()

            for x, y in [
                (10, 10),
                (301, 220),
                (301, 255),
                (800, 550)
            ]:
                assert before.pixel(x, y) == after.pixel(x, y)


def test_original_template_unchanged(template, configurations):
    generate(template, configurations)
    text = extract_text(template)
    assert "{{NAME}}" in text
    assert "{{ID}}" in text


def test_filename(template, configurations):
    result = generate(template, configurations)
    assert result["filename"] == "Sanjay.pdf"


def test_long_participant_name(template, configurations):
    result = generate_certificate(
        template,
        "Venkata Sai Krishna Chaitanya " * 3,
        "ARVR011",
        configurations
    )
    assert result["text_fitting"]["{{NAME}}"]["reduced"]


def test_empty_name(template, configurations):
    with pytest.raises(ValueError):
        generate_certificate(
            template, "", "ARVR011", configurations
        )


def test_empty_id(template, configurations):
    with pytest.raises(ValueError):
        generate_certificate(
            template, "Sanjay", "", configurations
        )


def test_missing_configuration(template, configurations):
    configurations.pop("{{ID}}")
    with pytest.raises(ValueError):
        generate(template, configurations)


def test_invalid_boundaries(template, configurations):
    configurations["{{NAME}}"]["right"] = 1000
    with pytest.raises(ValueError):
        generate(template, configurations)


def test_pdf_validation(template, configurations):
    result = generate(template, configurations)
    assert result["validation"]["valid"]


def test_invalid_pdf_validation():
    result = validate_generated_pdf(
        b"invalid-pdf", "Sanjay", "ARVR011"
    )
    assert not result["valid"]


def test_preview_generation(template, configurations):
    result = generate(template, configurations)
    preview = create_certificate_preview(result["pdf_bytes"])
    assert preview.startswith(b"\x89PNG")


def test_independent_certificates(template, configurations):
    first = generate(template, configurations)

    second = generate_certificate(
        template, "Rahul", "ARVR012", configurations
    )

    first_text = extract_text(first["pdf_bytes"])
    second_text = extract_text(second["pdf_bytes"])

    assert "Sanjay" in first_text
    assert "Rahul" not in first_text
    assert "Rahul" in second_text
    assert "Sanjay" not in second_text


def test_leading_zero_id(template, configurations):
    result = generate_certificate(
        template, "Sanjay", "00011", configurations
    )
    assert "00011" in extract_text(result["pdf_bytes"])
