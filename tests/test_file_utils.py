from utils.file_utils import (
    sanitize_filename,
    generate_filename
)


def test_normal_filename():
    assert generate_filename("Sanjay") == "Sanjay.pdf"


def test_full_name():
    assert generate_filename(
        "Sanjay Nishanth"
    ) == "Sanjay Nishanth.pdf"


def test_duplicate_names():
    used = set()

    assert generate_filename(
        "Sanjay", used
    ) == "Sanjay.pdf"

    assert generate_filename(
        "Sanjay", used
    ) == "Sanjay_2.pdf"

    assert generate_filename(
        "Sanjay", used
    ) == "Sanjay_3.pdf"


def test_case_insensitive_duplicates():
    used = set()
    generate_filename("Sanjay", used)

    assert generate_filename(
        "SANJAY", used
    ) == "SANJAY_2.pdf"


def test_invalid_characters():
    assert sanitize_filename(
        "Sai/Krishna"
    ) == "Sai_Krishna"


def test_empty_filename():
    assert generate_filename("") == "Participant.pdf"


def test_reserved_filename():
    assert generate_filename("CON") == "_CON.pdf"


def test_unicode_filename():
    name = "\u0c38\u0c02\u0c1c\u0c2f\u0c4d"
    assert generate_filename(name) == name + ".pdf"


def test_long_filename():
    filename = generate_filename("A" * 300)
    assert len(filename) <= 154


def test_extra_spaces():
    assert generate_filename(
        "  Sai   Krishna  "
    ) == "Sai Krishna.pdf"
