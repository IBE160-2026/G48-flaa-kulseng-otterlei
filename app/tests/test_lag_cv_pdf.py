"""AD-13, issue #29: lag_cv_pdf.py virker med pakkene i requirements.txt.

PDF-en sammenlignes ikke byte for byte med cv.pdf i repoet, fordi
komprimeringen avhenger av zlib-versjonen Python er bygget med.
"""

from testdata.lag_cv_pdf import EKSEMPLER, lag_pdf


def test_lager_pdf_fra_cv_kilde(tmp_path):
    ut = tmp_path / "cv.pdf"
    lag_pdf(EKSEMPLER / "A" / "cv_kilde.txt", ut)
    assert ut.read_bytes().startswith(b"%PDF-")
