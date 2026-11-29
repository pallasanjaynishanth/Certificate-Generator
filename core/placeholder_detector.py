
import pymupdf


PLACEHOLDERS = ("{{NAME}}", "{{ID}}")


def color_to_rgb(color):

    return (
        ((color >> 16) & 255) / 255,
        ((color >> 8) & 255) / 255,
        (color & 255) / 255
    )


def color_to_hex(color):

    return f"#{color & 0xFFFFFF:06X}"


def rect_to_dict(rect):

    return {
        "x0": float(rect.x0),
        "y0": float(rect.y0),
        "x1": float(rect.x1),
        "y1": float(rect.y1)
    }


def extract_lines(page):

    raw_data = page.get_text("rawdict")

    lines = []

    for block in raw_data["blocks"]:

        if block.get("type") != 0:
            continue

        for line in block.get("lines", []):

            characters = []

            for span in line.get("spans", []):

                for char in span.get("chars", []):

                    characters.append({
                        "text": char["c"],
                        "bbox": char["bbox"],
                        "origin": char["origin"],
                        "font": span["font"],
                        "size": span["size"],
                        "color": span["color"],
                        "flags": span["flags"],
                        "ascender": span.get(
                            "ascender", 1.0
                        ),
                        "descender": span.get(
                            "descender", -0.25
                        )
                    })

            if characters:

                lines.append({
                    "text": "".join(
                        c["text"]
                        for c in characters
                    ),
                    "characters": characters,
                    "direction": line.get(
                        "dir", (1.0, 0.0)
                    )
                })

    return lines


def build_placeholder_details(
    placeholder,
    characters,
    direction
):

    bbox = pymupdf.Rect(
        characters[0]["bbox"]
    )

    for char in characters[1:]:

        bbox |= pymupdf.Rect(
            char["bbox"]
        )

    first = characters[0]

    styles = {
        (
            char["font"],
            round(char["size"], 3),
            char["color"],
            char["flags"]
        )
        for char in characters
    }

    horizontal = (
        abs(direction[0] - 1.0) < 0.001
        and abs(direction[1]) < 0.001
    )

    return {
        "placeholder": placeholder,
        "bbox": rect_to_dict(bbox),
        "x": float(bbox.x0),
        "y": float(bbox.y0),
        "width": float(bbox.width),
        "height": float(bbox.height),
        "center_x": float(
            (bbox.x0 + bbox.x1) / 2
        ),
        "center_y": float(
            (bbox.y0 + bbox.y1) / 2
        ),
        "baseline": {
            "x": float(first["origin"][0]),
            "y": float(first["origin"][1])
        },
        "font": first["font"],
        "font_size": float(first["size"]),
        "font_color": color_to_hex(
            first["color"]
        ),
        "font_color_rgb": color_to_rgb(
            first["color"]
        ),
        "font_flags": first["flags"],
        "ascender": first["ascender"],
        "descender": first["descender"],
        "direction": list(direction),
        "horizontal": horizontal,
        "mixed_formatting": len(styles) > 1,
        "character_count": len(characters)
    }


def detect_placeholders(page):

    results = {
        placeholder: []
        for placeholder in PLACEHOLDERS
    }

    lines = extract_lines(page)

    for line in lines:

        text = line["text"]
        characters = line["characters"]

        for placeholder in PLACEHOLDERS:

            start = 0

            while True:

                index = text.find(
                    placeholder, start
                )

                if index == -1:
                    break

                end = index + len(placeholder)

                matched_characters = (
                    characters[index:end]
                )

                details = (
                    build_placeholder_details(
                        placeholder,
                        matched_characters,
                        line["direction"]
                    )
                )

                results[placeholder].append(
                    details
                )

                start = end

    return results


def validate_placeholders(results):

    errors = []
    warnings = []

    for placeholder in PLACEHOLDERS:

        matches = results.get(
            placeholder, []
        )

        if not matches:

            errors.append(
                f"{placeholder} was not detected."
            )

        elif len(matches) > 1:

            errors.append(
                f"Multiple occurrences of "
                f"{placeholder} detected."
            )

        else:

            details = matches[0]

            if details["mixed_formatting"]:

                errors.append(
                    f"{placeholder} contains "
                    "mixed font formatting."
                )

            if not details["horizontal"]:

                errors.append(
                    f"{placeholder} contains "
                    "unsupported rotated text."
                )

            if details["font_size"] <= 0:

                errors.append(
                    f"{placeholder} has an "
                    "invalid font size."
                )

    if not errors:

        warnings.append(
            "Detected bounding boxes describe "
            "the existing placeholder text, "
            "not the full available text area."
        )

    return {
        "ready": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }
