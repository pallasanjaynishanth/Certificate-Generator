import io
import time
import zipfile

import pandas as pd

from core.fast_certificate_generator import (
    prepare_certificate_template,
    generate_fast_certificate
)


REQUIRED_COLUMNS = {
    "Participant Name",
    "Certificate ID"
}


def validate_bulk_input(participant_data):

    if not isinstance(participant_data, pd.DataFrame):

        raise ValueError(
            "Participant data must be a DataFrame."
        )

    if participant_data.empty:

        raise ValueError(
            "No participants available for generation."
        )

    missing_columns = (
        REQUIRED_COLUMNS - set(participant_data.columns)
    )

    if missing_columns:

        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data = participant_data.copy()

    for column in REQUIRED_COLUMNS:

        if data[column].isna().any():

            raise ValueError(
                f"Missing values in {column}."
            )

        data[column] = (
            data[column].astype(str).str.strip()
        )

        if data[column].eq("").any():

            raise ValueError(
                f"Empty values in {column}."
            )

    normalized_ids = (
        data["Certificate ID"].str.casefold()
    )

    if normalized_ids.duplicated().any():

        raise ValueError(
            "Duplicate certificate IDs are not allowed."
        )

    return data.reset_index(drop=True)


def generate_bulk_certificates(
    pdf_bytes,
    participant_data,
    font_configurations,
    progress_callback=None,
    full_render_validation=False
):

    if not pdf_bytes:

        raise ValueError(
            "Certificate template is empty."
        )

    if not font_configurations:

        raise ValueError(
            "Font configurations are missing."
        )

    for placeholder in ("{{NAME}}", "{{ID}}"):

        if placeholder not in font_configurations:

            raise ValueError(
                f"Missing configuration: {placeholder}"
            )

    data = validate_bulk_input(
        participant_data
    )

    start_time = time.perf_counter()

    # Prepare the certificate template only once.
    preparation_start = time.perf_counter()

    prepared_template = prepare_certificate_template(
        pdf_bytes
    )

    preparation_time = (
        time.perf_counter() - preparation_start
    )

    total = len(data)

    successful = []
    failed = []

    used_filenames = set()

    zip_buffer = io.BytesIO()

    generation_start = time.perf_counter()

    # PDFs already contain compressed streams.
    # Avoid unnecessary ZIP recompression.
    with zipfile.ZipFile(
        zip_buffer,
        mode="w",
        compression=zipfile.ZIP_STORED,
        allowZip64=True
    ) as archive:

        for index, row in enumerate(
            data[
                ["Participant Name", "Certificate ID"]
            ].itertuples(
                index=False,
                name=None
            ),
            start=1
        ):

            participant_name, certificate_id = row

            try:

                result = generate_fast_certificate(
                    prepared_template=prepared_template,
                    participant_name=participant_name,
                    certificate_id=certificate_id,
                    font_configurations=font_configurations,
                    used_filenames=used_filenames,

                    # Render the first successful certificate.
                    # Other certificates receive text validation.
                    render_check=(
                        full_render_validation
                        or len(successful) == 0
                    )
                )

                if not result["validation"]["valid"]:

                    raise ValueError(
                        "Generated certificate validation failed."
                    )

                archive.writestr(
                    result["filename"],
                    result["pdf_bytes"]
                )

                successful.append({
                    "Record": index,
                    "Participant Name": participant_name,
                    "Certificate ID": certificate_id,
                    "Filename": result["filename"],
                    "Status": "Success",
                    "Size (KB)": round(
                        len(result["pdf_bytes"]) / 1024,
                        2
                    )
                })

            except Exception as error:

                failed.append({
                    "Record": index,
                    "Participant Name": participant_name,
                    "Certificate ID": certificate_id,
                    "Status": "Failed",
                    "Error": str(error)
                })

            if progress_callback is not None:

                progress_callback(
                    index,
                    total,
                    participant_name
                )

    generation_time = (
        time.perf_counter() - generation_start
    )

    zip_bytes = zip_buffer.getvalue()

    integrity_start = time.perf_counter()

    # Verify ZIP integrity.
    with zipfile.ZipFile(
        io.BytesIO(zip_bytes),
        mode="r"
    ) as archive:

        invalid_file = archive.testzip()

        if invalid_file is not None:

            raise ValueError(
                f"ZIP integrity check failed: {invalid_file}"
            )

        if len(archive.namelist()) != len(successful):

            raise ValueError(
                "ZIP certificate count mismatch."
            )

    integrity_time = (
        time.perf_counter() - integrity_start
    )

    elapsed_time = (
        time.perf_counter() - start_time
    )

    successful_count = len(successful)

    failed_count = len(failed)

    success_rate = (
        successful_count / total
    ) * 100

    return {
        "total": total,
        "successful_count": successful_count,
        "failed_count": failed_count,
        "success_rate": round(success_rate, 2),

        "elapsed_time": round(
            elapsed_time, 2
        ),

        "average_time": round(
            elapsed_time / total, 3
        ),

        "preparation_time": round(
            preparation_time, 3
        ),

        "generation_time": round(
            generation_time, 3
        ),

        "integrity_time": round(
            integrity_time, 3
        ),

        "certificates_per_second": round(
            successful_count / elapsed_time, 2
        ) if elapsed_time > 0 else 0,

        "successful": successful,
        "failed": failed,

        "zip_bytes": (
            zip_bytes
            if successful_count > 0
            else None
        ),

        "zip_size_mb": round(
            len(zip_bytes) / (1024 * 1024), 2
        ) if successful_count else 0,

        "complete": failed_count == 0,

        "engine": "Optimized Fast Generation",

        "validation_mode": (
            "Full rendering"
            if full_render_validation
            else "Fast validation"
        )
    }
