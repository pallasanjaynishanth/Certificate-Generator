
import math

from core.font_manager import (
    find_missing_characters
)


def measure_text(
    text,
    font,
    font_size
):

    return float(
        font.text_length(
            str(text),
            fontsize=float(font_size)
        )
    )


def fit_text(
    text,
    font,
    original_size,
    max_width,
    min_size=8
):

    text = str(text).strip()

    if not text:

        raise ValueError(
            "Text cannot be empty."
        )

    if "\n" in text or "\r" in text:

        raise ValueError(
            "Multiline text is not supported."
        )

    values = [
        original_size,
        max_width,
        min_size
    ]

    if not all(
        math.isfinite(float(value))
        for value in values
    ):

        raise ValueError(
            "Invalid numeric settings."
        )

    if original_size <= 0:

        raise ValueError(
            "Original font size must be positive."
        )

    if max_width <= 0:

        raise ValueError(
            "Available width must be positive."
        )

    if min_size <= 0 or min_size > original_size:

        raise ValueError(
            "Invalid minimum font size."
        )

    missing = find_missing_characters(
        font,
        text
    )

    if missing:

        raise ValueError(
            "Unsupported characters: "
            + ", ".join(missing)
        )

    original_width = measure_text(
        text,
        font,
        original_size
    )

    if original_width <= max_width:

        final_size = float(original_size)

    else:

        calculated_size = (
            original_size
            * max_width
            / original_width
        )

        final_size = max(
            min_size,
            math.floor(
                calculated_size * 100
            ) / 100
        )

    final_width = measure_text(
        text,
        font,
        final_size
    )

    fits = final_width <= max_width + 0.0001

    return {
        "text": text,
        "original_size": float(original_size),
        "font_size": final_size,
        "original_width": original_width,
        "text_width": final_width,
        "max_width": float(max_width),
        "reduced": final_size < original_size,
        "fits": fits,
        "reduction_percent": round(
            (
                1 - final_size / original_size
            ) * 100,
            2
        )
    }


def calculate_position(
    text_width,
    left,
    right,
    baseline,
    alignment="center"
):

    if right <= left:

        raise ValueError(
            "Invalid text boundaries."
        )

    available_width = right - left

    if text_width < 0:

        raise ValueError(
            "Text width cannot be negative."
        )

    if text_width > available_width + 0.0001:

        raise ValueError(
            "Text exceeds available width."
        )

    if alignment == "left":

        x = left

    elif alignment == "center":

        x = left + (
            available_width - text_width
        ) / 2

    elif alignment == "right":

        x = right - text_width

    else:

        raise ValueError(
            "Invalid text alignment."
        )

    return {
        "x": float(x),
        "y": float(baseline)
    }


def fit_placeholder(
    text,
    font,
    details,
    left,
    right,
    alignment="center",
    min_size=8
):

    fitted = fit_text(
        text=text,
        font=font,
        original_size=details["font_size"],
        max_width=right - left,
        min_size=min_size
    )

    if not fitted["fits"]:

        raise ValueError(
            "Text cannot fit within the "
            "available width at the minimum "
            "allowed font size."
        )

    position = calculate_position(
        text_width=fitted["text_width"],
        left=left,
        right=right,
        baseline=details["baseline"]["y"],
        alignment=alignment
    )

    return {
        **fitted,
        "position": position,
        "color": details["font_color_rgb"],
        "alignment": alignment,
        "left": left,
        "right": right
    }
