
import re
import unicodedata


RESERVED_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *{f"COM{i}" for i in range(1, 10)},
    *{f"LPT{i}" for i in range(1, 10)}
}


def sanitize_filename(name):

    name = unicodedata.normalize(
        "NFC",
        str(name)
    ).strip()

    name = re.sub(
        r'[<>:"/\\|?*\x00-\x1f]',
        "_",
        name
    )

    name = re.sub(r"\s+", " ", name)

    name = name.strip(" .")

    if not name:
        name = "Participant"

    if name.split(".")[0].upper() in RESERVED_NAMES:
        name = "_" + name

    return name[:150].rstrip(" .")


def generate_filename(
    participant_name,
    used_filenames=None
):

    if used_filenames is None:
        used_filenames = set()

    base = sanitize_filename(
        participant_name
    )

    filename = f"{base}.pdf"

    existing = {
        item.casefold()
        for item in used_filenames
    }

    counter = 2

    while filename.casefold() in existing:

        filename = f"{base}_{counter}.pdf"

        counter += 1

    used_filenames.add(filename)

    return filename
