from core.background_cleanup import (
    cleanup_embedded_placeholders
)
from collections import Counter

import pymupdf

from core.placeholder_detector import (
    detect_placeholders,
    validate_placeholders
)

from core.text_fitter import (
    fit_placeholder
)

from utils.file_utils import (
    generate_filename
)


def normalize_text(text):

    return " ".join(str(text).split())


def character_counts(text):

    return Counter(
        character
        for character in text
        if not character.isspace()
    )


def validate_generated_pdf(
    pdf_bytes,
    participant_name,
    certificate_id
):

    errors = []

    try:

        with pymupdf.open(
            stream=pdf_bytes,
            filetype="pdf"
        ) as document:

            if document.page_count != 1:

                errors.append(
                    "Generated PDF must contain one page."
                )

            else:

                page = document[0]

                text = normalize_text(
                    page.get_text()
                )

                if "{{NAME}}" in text:

                    errors.append(
                        "Name placeholder still exists."
                    )

                if "{{ID}}" in text:

                    errors.append(
                        "ID placeholder still exists."
                    )

                if normalize_text(
                    participant_name
                ) not in text:

                    errors.append(
                        "Participant name not found."
                    )

                if normalize_text(
                    certificate_id
                ) not in text:

                    errors.append(
                        "Certificate ID not found."
                    )

                # Ensure the page can be rendered.
                page.get_pixmap(
                    matrix=pymupdf.Matrix(1, 1),
                    alpha=False
                )

    except Exception as error:

        errors.append(
            f"Invalid generated PDF: {error}"
        )

    return {
        "valid": not errors,
        "errors": errors
    }


def remove_placeholders(
    page,
    placeholders
):

    original_text = page.get_text()

    expected_text = original_text

    for placeholder in ("{{NAME}}", "{{ID}}"):

        expected_text = expected_text.replace(
            placeholder,
            "",
            1
        )

        details = placeholders[
            placeholder
        ][0]

        bbox = details["bbox"]

        rectangle = pymupdf.Rect(
            bbox["x0"],
            bbox["y0"],
            bbox["x1"],
            bbox["y1"]
        )

        if rectangle.is_empty:

            raise ValueError(
                f"Invalid area for {placeholder}."
            )

        page.add_redact_annot(
            rectangle,
            fill=False,
            cross_out=False
        )

    # Remove text only.
    # Preserve images and vector graphics.
    page.apply_redactions(
        images=0,
        graphics=0,
        text=0
    )

    remaining_text = page.get_text()

    if (
        "{{NAME}}" in remaining_text
        or "{{ID}}" in remaining_text
    ):

        raise ValueError(
            "Placeholder removal failed."
        )

    # Detect accidental removal of nearby text.
    if character_counts(
        remaining_text
    ) != character_counts(expected_text):

        raise ValueError(
            "Placeholder removal affected other text. "
            "Adjust the template before generating."
        )


def prepare_text(
    text,
    details,
    configuration,
    page_rect
):

    left = float(configuration["left"])
    right = float(configuration["right"])

    if (
        left < page_rect.x0
        or right > page_rect.x1
        or right <= left
    ):

        raise ValueError(
            "Text boundaries exceed the page."
        )

    font = configuration[
        "font_info"
    ]["font"]

    fitted = fit_placeholder(
        text=text,
        font=font,
        details=details,
        left=left,
        right=right,
        alignment=configuration["alignment"],
        min_size=configuration["min_size"]
    )

    baseline = fitted["position"]["y"]

    top = (
        baseline
        - font.ascender * fitted["font_size"]
    )

    bottom = (
        baseline
        - font.descender * fitted["font_size"]
    )

    if (
        top < page_rect.y0
        or bottom > page_rect.y1
    ):

        raise ValueError(
            "Replacement text exceeds "
            "vertical page boundaries."
        )

    return fitted


def insert_personalized_text(
    page,
    fitted,
    font_info
):

    position = pymupdf.Point(
        fitted["position"]["x"],
        fitted["position"]["y"]
    )

    writer = pymupdf.TextWriter(
        page.rect
    )

    writer.append(
        position,
        fitted["text"],
        font=font_info["font"],
        fontsize=fitted["font_size"]
    )

    writer.write_text(
        page,
        color=tuple(fitted["color"]),
        overlay=True
    )

def generate_certificate(
    pdf_bytes,
    participant_name,
    certificate_id,
    font_configurations,
    used_filenames=None,
    smart_cleanup=True
):

    participant_name = str(
        participant_name
    ).strip()

    certificate_id = str(
        certificate_id
    ).strip()

    if not participant_name:

        raise ValueError(
            "Participant name is required."
        )

    if not certificate_id:

        raise ValueError(
            "Certificate ID is required."
        )

    for value in (
        participant_name,
        certificate_id
    ):

        if "\n" in value or "\r" in value:

            raise ValueError(
                "Multiline values are not supported."
            )

        if (
            "{{NAME}}" in value
            or "{{ID}}" in value
        ):

            raise ValueError(
                "Participant values cannot "
                "contain template placeholders."
            )

    values = {
        "{{NAME}}": participant_name,
        "{{ID}}": certificate_id
    }

    fitted_results = {}

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        if document.needs_pass:

            raise ValueError(
                "Password-protected PDF."
            )

        if document.page_count != 1:

            raise ValueError(
                "Template must contain one page."
            )

        page = document[0]

        if page.rotation != 0:

            raise ValueError(
                "Rotated templates are unsupported."
            )

        placeholders = detect_placeholders(
            page
        )

        validation = validate_placeholders(
            placeholders
        )

        if not validation["ready"]:

            raise ValueError(
                "Invalid template: "
                + "; ".join(validation["errors"])
            )

        # Calculate all text placements before
        # modifying the certificate.

        for placeholder, value in values.items():

            if placeholder not in font_configurations:

                raise ValueError(
                    f"Missing configuration: "
                    f"{placeholder}"
                )

            details = placeholders[
                placeholder
            ][0]

            configuration = font_configurations[
                placeholder
            ]

            fitted_results[placeholder] = (
                prepare_text(
                    text=value,
                    details=details,
                    configuration=configuration,
                    page_rect=page.rect
                )
            )

        # Remove original searchable placeholders.
        remove_placeholders(page, placeholders)

        # Repair embedded ghost text before inserting participant data.
        if smart_cleanup:
            cleanup_embedded_placeholders(page, placeholders)

        # Insert personalized text.
        for placeholder in values:

            insert_personalized_text(
                page=page,
                fitted=fitted_results[placeholder],
                font_info=font_configurations[
                    placeholder
                ]["font_info"]
            )

        # Serialize the generated PDF.
        generated_bytes = document.tobytes(
            garbage=4,
            deflate=True
        )

    # Validate the generated document.
    result = validate_generated_pdf(
        generated_bytes,
        participant_name,
        certificate_id
    )

    if not result["valid"]:

        raise ValueError(
            "Generated PDF validation failed: "
            + "; ".join(result["errors"])
        )

    filename = generate_filename(
        participant_name,
        used_filenames
    )

    return {
        "participant_name": participant_name,
        "certificate_id": certificate_id,
        "filename": filename,
        "pdf_bytes": generated_bytes,
        "text_fitting": fitted_results,
        "validation": result
    }


def create_certificate_preview(
    pdf_bytes,
    zoom=1.5
):

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        page = document[0]

        pixmap = page.get_pixmap(
            matrix=pymupdf.Matrix(
                zoom,
                zoom
            ),
            alpha=False
        )

        return pixmap.tobytes("png")
