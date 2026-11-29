import hashlib
import json

import pandas as pd
import streamlit as st

from core.bulk_generator import (
    generate_bulk_certificates
)


def create_bulk_signature(
    pdf_bytes,
    participant_data,
    font_configurations
):

    font_details = {}

    for placeholder, config in sorted(
        font_configurations.items()
    ):

        font_info = config["font_info"]

        font_bytes = font_info.get(
            "font_bytes"
        )

        font_hash = (
            hashlib.sha256(font_bytes).hexdigest()
            if font_bytes
            else None
        )

        font_details[placeholder] = {
            "font_name": font_info.get("font_name"),
            "font_code": font_info.get("font_code"),
            "font_hash": font_hash,
            "source": font_info.get("source"),
            "left": config["left"],
            "right": config["right"],
            "alignment": config["alignment"],
            "min_size": config["min_size"]
        }

    signature_data = {
        "template": hashlib.sha256(
            pdf_bytes
        ).hexdigest(),

        "participants": participant_data[
            ["Participant Name", "Certificate ID"]
        ].to_dict(orient="records"),

        "fonts": font_details
    }

    encoded = json.dumps(
        signature_data,
        sort_keys=True,
        ensure_ascii=False,
        default=str
    ).encode("utf-8")

    return hashlib.sha256(
        encoded
    ).hexdigest()


def clear_bulk_results():

    st.session_state.pop(
        "bulk_result",
        None
    )

    st.session_state.pop(
        "bulk_signature",
        None
    )


def render_bulk_generation(
    pdf_bytes,
    participant_data,
    font_configurations
):

    st.divider()

    st.header(
        "7. Bulk Certificate Generation"
    )

    st.caption(
        "Generate all personalized certificates "
        "and download them in a single ZIP file."
    )

    total = len(participant_data)

    if total == 0:

        clear_bulk_results()

        st.warning(
            "No valid participants available."
        )

        return

    signature = create_bulk_signature(
        pdf_bytes,
        participant_data,
        font_configurations
    )

    if st.session_state.get(
        "bulk_signature"
    ) != signature:

        clear_bulk_results()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Participants",
        total
    )

    col2.metric(
        "Output Format",
        "PDF"
    )

    col3.metric(
        "Download Format",
        "ZIP"
    )

    with st.expander(
        "View participants to be processed"
    ):

        st.dataframe(
            participant_data,
            use_container_width=True,
            hide_index=True
        )

    st.info(
        f"{total} personalized certificates "
        "will be generated."
    )

    generate_clicked = st.button(
        f"Generate All {total} Certificates",
        type="primary",
        use_container_width=True,
        key="generate_bulk_certificates"
    )

    if (
        generate_clicked
        and not st.session_state.get(
            "bulk_result", {}
        ).get("complete", False)
    ):

        clear_bulk_results()

        progress_bar = st.progress(0)

        progress_text = st.empty()

        def update_progress(
            completed,
            total_records,
            participant_name
        ):

            progress_bar.progress(
                completed / total_records
            )

            progress_text.text(
                f"Processed {completed}/{total_records}: "
                f"{participant_name}"
            )

        try:

            with st.spinner(
                "Generating personalized certificates..."
            ):

                result = generate_bulk_certificates(
                    pdf_bytes=pdf_bytes,
                    participant_data=participant_data,
                    font_configurations=font_configurations,
                    progress_callback=update_progress
                )

            progress_bar.progress(1.0)

            progress_text.text(
                "Bulk generation finished."
            )

            st.session_state[
                "bulk_result"
            ] = result

            st.session_state[
                "bulk_signature"
            ] = signature

        except Exception as error:

            clear_bulk_results()

            progress_text.empty()

            progress_bar.empty()

            st.error(
                f"Bulk generation failed: {error}"
            )

    result = st.session_state.get(
        "bulk_result"
    )

    if result is None:
        return

    st.subheader(
        "Generation Results"
    )

    if result["complete"]:

        st.success(
            "All certificates generated successfully!"
        )

    elif result["successful_count"] > 0:

        st.warning(
            "Some certificates could not be generated. "
            "Review the failure report."
        )

    else:

        st.error(
            "No certificates were generated."
        )

    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        "Total",
        result["total"]
    )

    m2.metric(
        "Successful",
        result["successful_count"]
    )

    m3.metric(
        "Failed",
        result["failed_count"]
    )

    m4.metric(
        "Success Rate",
        f'{result["success_rate"]:.2f}%'
    )

    p1, p2, p3 = st.columns(3)

    p1.metric(
        "Generation Time",
        f'{result["elapsed_time"]:.2f} s'
    )

    p2.metric(
        "Average Time / Certificate",
        f'{result["average_time"]:.3f} s'
    )

    p3.metric(
        "ZIP Size",
        f'{result["zip_size_mb"]:.2f} MB'
    )


    with st.expander("Detailed Performance Analytics"):

        st.caption(
            result.get("engine", "Certificate Engine")
        )

        t1, t2 = st.columns(2)

        t1.metric(
            "Template Preparation",
            f'{result.get("preparation_time", 0):.3f} s'
        )

        t2.metric(
            "Certificate Processing",
            f'{result.get("generation_time", 0):.3f} s'
        )

        t3, t4 = st.columns(2)

        t3.metric(
            "ZIP Integrity Check",
            f'{result.get("integrity_time", 0):.3f} s'
        )

        t4.metric(
            "Certificates / Second",
            result.get("certificates_per_second", 0)
        )

        st.caption(
            "Validation mode: "
            + result.get("validation_mode", "Standard")
        )

    if result["successful"]:

        with st.expander(
            "Successfully generated certificates"
        ):

            st.dataframe(
                pd.DataFrame(
                    result["successful"]
                ),
                use_container_width=True,
                hide_index=True
            )

    if result["failed"]:

        st.subheader(
            "Failed Certificates"
        )

        failed_df = pd.DataFrame(
            result["failed"]
        )

        st.dataframe(
            failed_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            label="Download Failure Report",
            data=failed_df.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="failed_certificates.csv",
            mime="text/csv",
            use_container_width=True,
            on_click="ignore",
            key="download_failure_report"
        )

    if result["zip_bytes"]:

        st.divider()

        st.subheader(
            "Download Certificates"
        )

        st.caption(
            f'{result["successful_count"]} PDF certificates '
            "are available in the ZIP archive."
        )

        download_label = (
            "Download All Certificates (ZIP)"
            if result["complete"]
            else "Download Successful Certificates (ZIP)"
        )

        st.download_button(
            label=download_label,
            data=result["zip_bytes"],
            file_name="Certificates.zip",
            mime="application/zip",
            type="primary",
            use_container_width=True,
            on_click="ignore",
            key="download_bulk_zip"
        )
