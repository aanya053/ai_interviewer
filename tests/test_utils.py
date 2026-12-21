import utils
from utils import (
    ResumeExtractionError,
    ResumeValidationError,
    extract_pdf_text,
    validate_candidate_details,
    validate_pdf_upload,
)


def make_text_pdf(text):
    escaped_text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 20 250 Td ({escaped_text}) Tj ET".encode("ascii")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 300] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode("ascii")
        + stream
        + b"\nendstream",
    ]
    document = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, content in enumerate(objects, start=1):
        offsets.append(len(document))
        document.extend(f"{index} 0 obj\n".encode("ascii"))
        document.extend(content)
        document.extend(b"\nendobj\n")
    xref_offset = len(document)
    document.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    document.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        document.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    document.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(document)


def test_candidate_details_are_trimmed_and_required():
    assert validate_candidate_details("  Maya  ", " Engineer ") == ("Maya", "Engineer")


def test_candidate_details_reject_blank_values():
    try:
        validate_candidate_details(" ", "Engineer")
    except ValueError as exc:
        assert "name" in str(exc).lower()
    else:
        raise AssertionError("Blank candidate name should be rejected.")


def test_pdf_validation_checks_extension_signature_and_size():
    valid_content = b"%PDF-1.4 sample"
    validate_pdf_upload("resume.PDF", valid_content, 1)
    oversized_content = b"%PDF-" + b"x" * (1024 * 1024)

    for filename, content, expected in (
        ("resume.txt", valid_content, "PDF"),
        ("resume.pdf", b"not a pdf", "signature"),
        ("resume.pdf", oversized_content, "larger"),
        ("resume.pdf", b"", "empty"),
    ):
        try:
            validate_pdf_upload(filename, content, 1)
        except (ResumeValidationError, ValueError) as exc:
            assert expected.lower() in str(exc).lower()
        else:
            raise AssertionError(f"Expected validation failure mentioning {expected}.")


def test_pdf_extraction_normalizes_readable_text(monkeypatch):
    class FakePage:
        def extract_text(self):
            return "Candidate   profile\n\n\nProject experience " * 8

    class FakeReader:
        is_encrypted = False
        pages = [FakePage()]

        def __init__(self, _stream, strict=False):
            self.strict = strict

    monkeypatch.setattr(utils, "PdfReader", FakeReader)
    extracted = extract_pdf_text(b"%PDF-1.4 fake-but-mocked")
    assert "Candidate profile" in extracted
    assert "\n\n\n" not in extracted


def test_pdf_extraction_reads_real_pdf_text():
    resume = (
        "Candidate has experience building reliable Python applications and APIs. "
        "They worked on a team project, tested changes, and documented the results."
    )
    extracted = extract_pdf_text(make_text_pdf(resume))
    assert "Python applications" in extracted
    assert "documented the results" in extracted


def test_pdf_extraction_rejects_empty_text():
    class BlankPage:
        def extract_text(self):
            return ""

    class BlankReader:
        is_encrypted = False
        pages = [BlankPage()]

        def __init__(self, _stream, strict=False):
            pass

    original_reader = utils.PdfReader
    utils.PdfReader = BlankReader
    try:
        try:
            extract_pdf_text(b"%PDF-1.4 fake-but-mocked")
        except ResumeExtractionError as exc:
            assert "text" in str(exc).lower()
        else:
            raise AssertionError("A PDF with no extractable text should be rejected.")
    finally:
        utils.PdfReader = original_reader
