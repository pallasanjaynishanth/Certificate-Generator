
import pytest
import pymupdf

from core.text_fitter import (
    measure_text,
    fit_text,
    calculate_position,
    fit_placeholder
)


@pytest.fixture
def font():

    return pymupdf.Font("helv")


def test_text_measurement(font):

    width = measure_text(
        "Sanjay",
        font,
        30
    )

    assert width > 0


def test_short_name(font):

    result = fit_text(
        "Sai",
        font,
        36,
        300
    )

    assert result["font_size"] == 36
    assert result["fits"]


def test_long_name(font):

    result = fit_text(
        "Venkata Sai Krishna Chaitanya",
        font,
        36,
        200
    )

    assert result["reduced"]
    assert result["fits"]


def test_empty_name(font):

    with pytest.raises(ValueError):

        fit_text("", font, 30, 300)


def test_invalid_width(font):

    with pytest.raises(ValueError):

        fit_text("Sanjay", font, 30, 0)


def test_invalid_font_size(font):

    with pytest.raises(ValueError):

        fit_text("Sanjay", font, 0, 300)


def test_minimum_size_limit(font):

    result = fit_text(
        "A" * 200,
        font,
        36,
        20,
        min_size=8
    )

    assert result["font_size"] == 8
    assert not result["fits"]


def test_left_alignment():

    result = calculate_position(
        100, 50, 350, 200, "left"
    )

    assert result["x"] == 50


def test_center_alignment():

    result = calculate_position(
        100, 50, 350, 200, "center"
    )

    assert result["x"] == 150


def test_right_alignment():

    result = calculate_position(
        100, 50, 350, 200, "right"
    )

    assert result["x"] == 250


def test_invalid_alignment():

    with pytest.raises(ValueError):

        calculate_position(
            100, 50, 350, 200, "invalid"
        )


def test_text_overflow():

    with pytest.raises(ValueError):

        calculate_position(
            500, 50, 350, 200
        )


def test_certificate_id(font):

    result = fit_text(
        "ARVR011",
        font,
        12,
        150
    )

    assert result["fits"]
    assert result["font_size"] == 12


def test_original_baseline(font):

    details = {
        "font_size": 30,
        "baseline": {
            "x": 100,
            "y": 250
        },
        "font_color_rgb": (0, 0, 1)
    }

    result = fit_placeholder(
        text="Sanjay",
        font=font,
        details=details,
        left=50,
        right=400
    )

    assert result["position"]["y"] == 250
    assert result["color"] == (0, 0, 1)


def test_multiline_text(font):

    with pytest.raises(ValueError):

        fit_text(
            "Sai\nKrishna",
            font,
            30,
            300
        )


def test_unsupported_character(font):

    with pytest.raises(ValueError):

        fit_text(
            "\U0010FFFF",
            font,
            30,
            300
        )
