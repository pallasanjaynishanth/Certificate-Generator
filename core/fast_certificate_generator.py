
"""
Certify Studio - Optimized Fast Certificate Generator

Features:
- One-time template preparation
- Searchable placeholder removal
- Smart Background Cleanup V4
- Optimized bulk certificate generation
- Custom font support
- Automatic text fitting
- PDF validation
- Single ZIP and split ZIP compatibility
"""

import pymupdf

from core.placeholder_detector import (
    detect_placeholders,
    validate_placeholders
)

from core.certificate_generator import (
    normalize_text,
    remove_placeholders,
    prepare_text,
    insert_personalized_text
)

from core.background_cleanup import (
    cleanup_embedded_placeholders
)

from utils.file_utils import generate_filename


def prepare_certificate_template(
    pdf_bytes,
    smart_cleanup=True
):
    """
    Prepare and clean the reusable certificate template.

    Background cleanup is performed only once,
    regardless of the number of participants.
    """

    if not pdf_bytes:
        raise ValueError(
            "Certificate template is empty."
        )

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

        # Detect original placeholders.
        placeholders = detect_placeholders(page)

        validation = validate_placeholders(
            placeholders
        )

        if not validation["ready"]:
            raise ValueError(
                "Invalid template: "
                + "; ".join(validation["errors"])
            )

        # Preserve original placement and font details.
        details = {
            placeholder: placeholders[placeholder][0]
            for placeholder in ("{{NAME}}", "{{ID}}")
        }

        # Remove searchable placeholders only once.
        remove_placeholders(
            page,
            placeholders
        )

        # Smart Background Cleanup V4.
        # Remove embedded ghost text before preparing
        # the reusable bulk certificate template.
        if smart_cleanup:

            cleanup_embedded_placeholders(
                page,
                placeholders
            )

        # Verify searchable placeholders are removed.
        remaining_text = page.get_text()

        if (
            "{{NAME}}" in remaining_text
            or "{{ID}}" in remaining_text
        ):
            raise ValueError(
                "Template placeholder removal failed."
            )

        # Optimize the reusable template only once.
        clean_pdf = document.tobytes(
            garbage=4,
            deflate=True
        )

    return {
        "pdf_bytes": clean_pdf,
        "details": details
    }


def validate_fast_pdf(
    pdf_bytes,
    participant_name,
    certificate_id,
    render_check=False
):
    """
    Validate the generated personalized certificate.
    """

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

                # Render only when explicitly requested.
                if render_check:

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


def generate_fast_certificate(
    prepared_template,
    participant_name,
    certificate_id,
    font_configurations,
    used_filenames=None,
    render_check=False
):
    """
    Generate a personalized certificate using
    the already cleaned and optimized template.
    """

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
        stream=prepared_template["pdf_bytes"],
        filetype="pdf"
    ) as document:

        page = document[0]

        # Calculate personalized text positions.
        for placeholder, value in values.items():

            if placeholder not in font_configurations:

                raise ValueError(
                    f"Missing configuration: {placeholder}"
                )

            fitted_results[placeholder] = prepare_text(
                text=value,
                details=prepared_template[
                    "details"
                ][placeholder],
                configuration=font_configurations[
                    placeholder
                ],
                page_rect=page.rect
            )

        # Insert personalized text into the already
        # cleaned certificate template.
        for placeholder in values:

            insert_personalized_text(
                page=page,
                fitted=fitted_results[placeholder],
                font_info=font_configurations[
                    placeholder
                ]["font_info"]
            )

        # Avoid expensive repeated stream deduplication.
        generated_bytes = document.tobytes(
            garbage=1,
            deflate=True
        )

    # Validate the generated certificate.
    validation = validate_fast_pdf(
        generated_bytes,
        participant_name,
        certificate_id,
        render_check=render_check
    )

    if not validation["valid"]:

        raise ValueError(
            "Generated PDF validation failed: "
            + "; ".join(validation["errors"])
        )

    # Generate a unique and safe filename.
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
        "validation": validation
    }
