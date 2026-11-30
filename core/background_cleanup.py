
"""
Smart Background Cleanup V4
Certify Studio

Features:
- Full-region placeholder reconstruction.
- Separate padding for NAME and ID.
- Localized background repair.
- High-resolution rendering.
- Preservation of surrounding certificate graphics.
"""

import cv2
import numpy as np
import pymupdf


def cleanup_placeholder_background(
    page,
    details,
    padding=5,
    zoom=4
):
    """
    Remove embedded placeholder text from
    a localized certificate background region.
    """

    bbox = details["bbox"]

    # Define the placeholder cleanup region.
    target = pymupdf.Rect(
        bbox["x0"] - padding,
        bbox["y0"] - padding,
        bbox["x1"] + padding,
        bbox["y1"] + padding
    ) & page.rect

    if target.is_empty:
        return False

    # Include surrounding background pixels.
    context_padding = 8

    context = pymupdf.Rect(
        target.x0 - context_padding,
        target.y0 - context_padding,
        target.x1 + context_padding,
        target.y1 + context_padding
    ) & page.rect

    if context.is_empty:
        return False

    # Render the localized region.
    pixmap = page.get_pixmap(
        matrix=pymupdf.Matrix(zoom, zoom),
        clip=context,
        colorspace=pymupdf.csRGB,
        alpha=False
    )

    image = np.frombuffer(
        pixmap.samples,
        dtype=np.uint8
    ).reshape(
        pixmap.height,
        pixmap.width,
        3
    ).copy()

    height, width = image.shape[:2]

    if height < 5 or width < 5:
        return False

    # Convert PDF coordinates into pixel coordinates.
    x0 = max(
        0,
        int(np.floor(
            target.x0 * zoom - pixmap.x
        ))
    )

    y0 = max(
        0,
        int(np.floor(
            target.y0 * zoom - pixmap.y
        ))
    )

    x1 = min(
        width,
        int(np.ceil(
            target.x1 * zoom - pixmap.x
        ))
    )

    y1 = min(
        height,
        int(np.ceil(
            target.y1 * zoom - pixmap.y
        ))
    )

    # Validate cleanup boundaries.
    if x1 <= x0 or y1 <= y0:
        return False

    # Create a full-region cleanup mask.
    mask = np.zeros(
        (height, width),
        dtype=np.uint8
    )

    mask[y0:y1, x0:x1] = 255

    # Ensure surrounding pixels are available.
    if np.all(mask == 255):
        return False

    # Reconstruct the affected background.
    cleaned = cv2.inpaint(
        image,
        mask,
        inpaintRadius=7,
        flags=cv2.INPAINT_TELEA
    )

    # Extract only the repaired region.
    repaired = cleaned[
        y0:y1,
        x0:x1
    ].copy()

    if repaired.size == 0:
        return False

    # Convert RGB to OpenCV BGR format.
    repaired_bgr = cv2.cvtColor(
        repaired,
        cv2.COLOR_RGB2BGR
    )

    # Encode repaired pixels as lossless PNG.
    success, encoded = cv2.imencode(
        ".png",
        repaired_bgr
    )

    if not success:
        raise RuntimeError(
            "Background reconstruction failed."
        )

    # Calculate the exact overlay position.
    overlay_rect = pymupdf.Rect(
        (pixmap.x + x0) / zoom,
        (pixmap.y + y0) / zoom,
        (pixmap.x + x1) / zoom,
        (pixmap.y + y1) / zoom
    )

    # Insert only the repaired background region.
    page.insert_image(
        overlay_rect,
        stream=encoded.tobytes(),
        overlay=True,
        keep_proportion=False
    )

    return True


def cleanup_embedded_placeholders(
    page,
    placeholders
):
    """
    Clean embedded NAME and ID placeholders
    using independent cleanup settings.
    """

    results = {}

    # Field-specific cleanup settings.
    settings = {
        "{{NAME}}": {
            "padding": 5,
            "zoom": 4
        },
        "{{ID}}": {
            "padding": 0,
            "zoom": 4
        }
    }

    for placeholder in ("{{NAME}}", "{{ID}}"):

        results[placeholder] = False

        entries = placeholders.get(
            placeholder,
            []
        )

        configuration = settings[placeholder]

        for details in entries:

            cleaned = cleanup_placeholder_background(
                page=page,
                details=details,
                padding=configuration["padding"],
                zoom=configuration["zoom"]
            )

            results[placeholder] = (
                results[placeholder] or cleaned
            )

    return results
