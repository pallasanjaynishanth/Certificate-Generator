
import re
import pymupdf


FALLBACK_FONTS = {
    "Helvetica": "helv",
    "Helvetica Bold": "hebo",
    "Helvetica Italic": "heit",
    "Times Roman": "tiro",
    "Times Bold": "tibo",
    "Times Italic": "tiit",
    "Courier": "cour",
    "Courier Bold": "cobo"
}


def normalize_font_name(name):

    name = re.sub(
        r"^[A-Z]{6}\+",
        "",
        str(name)
    )

    return re.sub(
        r"[^a-zA-Z0-9]",
        "",
        name
    ).lower()


def get_pdf_fonts(pdf_bytes):

    fonts = []

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        for item in document[0].get_fonts(full=True):

            fonts.append({
                "xref": item[0],
                "extension": item[1],
                "type": item[2],
                "base_font": item[3],
                "resource_name": item[4],
                "encoding": item[5]
            })

    return fonts


def extract_embedded_font(pdf_bytes, detected_font):

    target = normalize_font_name(detected_font)

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        for item in document[0].get_fonts(full=True):

            xref = item[0]
            base_font = item[3]

            if xref <= 0:
                continue

            if normalize_font_name(base_font) != target:
                continue

            try:

                name, extension, font_type, content = (
                    document.extract_font(xref)
                )

                if not content:
                    continue

                font = pymupdf.Font(
                    fontbuffer=content
                )

                return {
                    "font": font,
                    "font_bytes": content,
                    "font_name": name,
                    "extension": extension,
                    "source": "Embedded PDF font",
                    "xref": xref
                }

            except Exception:
                continue

    return None


def load_custom_font(font_bytes):

    if not font_bytes:
        raise ValueError("The uploaded font is empty.")

    try:

        font = pymupdf.Font(
            fontbuffer=font_bytes
        )

        return {
            "font": font,
            "font_bytes": font_bytes,
            "font_name": font.name,
            "source": "Custom uploaded font",
            "xref": None
        }

    except Exception as error:

        raise ValueError(
            f"Invalid font file: {error}"
        ) from error


def load_fallback_font(font_name="Helvetica"):

    if font_name not in FALLBACK_FONTS:
        raise ValueError("Unsupported fallback font.")

    code = FALLBACK_FONTS[font_name]

    font = pymupdf.Font(fontname=code)

    return {
        "font": font,
        "font_bytes": None,
        "font_name": font_name,
        "font_code": code,
        "source": "Standard fallback font",
        "xref": None
    }


def find_missing_characters(font, text):

    missing = set()

    for character in str(text):

        if character.isspace():
            continue

        if not font.has_glyph(
            ord(character),
            fallback=False
        ):
            missing.add(character)

    return sorted(missing)


def resolve_font(
    pdf_bytes,
    detected_font,
    sample_text,
    custom_font_bytes=None,
    fallback_name="Helvetica",
    allow_fallback=False
):

    if custom_font_bytes is not None:

        result = load_custom_font(
            custom_font_bytes
        )

        missing = find_missing_characters(
            result["font"],
            sample_text
        )

        if missing:
            raise ValueError(
                "Custom font does not support: "
                + ", ".join(missing)
            )

        return result

    embedded = extract_embedded_font(
        pdf_bytes,
        detected_font
    )

    if embedded is not None:

        missing = find_missing_characters(
            embedded["font"],
            sample_text
        )

        if not missing:
            return embedded

    if not allow_fallback:

        raise ValueError(
            "The original font could not be "
            "reused for all required characters. "
            "Upload the original TTF/OTF font "
            "or explicitly allow a fallback."
        )

    result = load_fallback_font(
        fallback_name
    )

    missing = find_missing_characters(
        result["font"],
        sample_text
    )

    if missing:

        raise ValueError(
            "Fallback font does not support: "
            + ", ".join(missing)
        )

    return result
