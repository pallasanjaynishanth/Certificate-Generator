import pytest
import pymupdf

from core.font_manager import (
    normalize_font_name,
    load_fallback_font,
    load_custom_font,
    find_missing_characters,
    get_pdf_fonts,
    resolve_font
)


def create_pdf():
    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text(
            (100, 100),
            "{{NAME}}",
            fontname="helv"
        )
        return document.tobytes()


def test_font_name_normalization():
    assert normalize_font_name(
        "ABCDEF+Montserrat-Bold"
    ) == "montserratbold"


def test_fallback_font():
    result = load_fallback_font("Helvetica")
    assert result["font"] is not None


def test_bold_font():
    result = load_fallback_font("Helvetica Bold")
    assert result["font"] is not None


def test_invalid_fallback():
    with pytest.raises(ValueError):
        load_fallback_font("InvalidFont")


def test_empty_custom_font():
    with pytest.raises(ValueError):
        load_custom_font(b"")


def test_invalid_custom_font():
    with pytest.raises(ValueError):
        load_custom_font(b"invalid-font-data")


def test_character_coverage():
    result = load_fallback_font()
    missing = find_missing_characters(
        result["font"],
        "Sanjay ARVR011"
    )
    assert missing == []


def test_missing_character():
    result = load_fallback_font()
    missing = find_missing_characters(
        result["font"],
        "\U0010FFFF"
    )
    assert missing


def test_pdf_font_extraction():
    fonts = get_pdf_fonts(create_pdf())
    assert len(fonts) >= 1


def test_fallback_requires_permission():
    with pytest.raises(ValueError):
        resolve_font(
            pdf_bytes=create_pdf(),
            detected_font="UnknownFont",
            sample_text="Sanjay",
            allow_fallback=False
        )


def test_approved_fallback():
    result = resolve_font(
        pdf_bytes=create_pdf(),
        detected_font="UnknownFont",
        sample_text="Sanjay",
        allow_fallback=True
    )
    assert result["source"] == "Standard fallback font"
