
import pymupdf

from core.placeholder_detector import (
    detect_placeholders,
    validate_placeholders
)


def create_detection_preview(
    document,
    placeholders
):

    # Use a temporary copy so the original
    # certificate remains unchanged.

    with pymupdf.open(
        stream=document.tobytes(),
        filetype="pdf"
    ) as preview_document:

        page = preview_document[0]

        colors = {
            "{{NAME}}": (0, 0.7, 0.2),
            "{{ID}}": (0.1, 0.4, 1)
        }

        for placeholder, matches in (
            placeholders.items()
        ):

            for details in matches:

                bbox = details["bbox"]

                rect = pymupdf.Rect(
                    bbox["x0"],
                    bbox["y0"],
                    bbox["x1"],
                    bbox["y1"]
                )

                page.draw_rect(
                    rect,
                    color=colors[placeholder],
                    width=1.5,
                    overlay=True
                )

                baseline = details["baseline"]

                page.draw_line(
                    pymupdf.Point(
                        rect.x0,
                        baseline["y"]
                    ),
                    pymupdf.Point(
                        rect.x1,
                        baseline["y"]
                    ),
                    color=(1, 0, 0),
                    width=0.7,
                    overlay=True
                )

        return page.get_pixmap(
            matrix=pymupdf.Matrix(1.5, 1.5),
            alpha=False
        ).tobytes("png")


def process_template(pdf_bytes):

    if not pdf_bytes:

        raise ValueError(
            "The uploaded PDF is empty."
        )

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        if document.needs_pass:

            raise ValueError(
                "Password-protected PDF."
            )

        if len(document) != 1:

            raise ValueError(
                "Upload a single-page "
                "certificate PDF."
            )

        page = document[0]

        advanced = detect_placeholders(page)

        validation = validate_placeholders(
            advanced
        )

        if page.rotation != 0:

            validation["errors"].append(
                "Rotated PDF pages are not "
                "supported in this version."
            )

            validation["ready"] = False

        # Maintain compatibility with Phase 3.

        placeholders = {
            key: [
                details["bbox"]
                for details in matches
            ]
            for key, matches in advanced.items()
        }

        original_preview = page.get_pixmap(
            matrix=pymupdf.Matrix(1.5, 1.5),
            alpha=False
        ).tobytes("png")

        detection_preview = (
            create_detection_preview(
                document,
                advanced
            )
        )

        return {
            "page_count": len(document),
            "width": float(page.rect.width),
            "height": float(page.rect.height),
            "orientation": (
                "Landscape"
                if page.rect.width
                > page.rect.height
                else "Portrait"
            ),
            "rotation": page.rotation,
            "text": page.get_text(),
            "placeholders": placeholders,
            "advanced_placeholders": advanced,
            "validation": validation,
            "preview": original_preview,
            "detection_preview": (
                detection_preview
            )
        }
