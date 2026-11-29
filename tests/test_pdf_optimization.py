import pymupdf
import pytest
from core.pdf_optimization import optimize_pdf

@pytest.mark.parametrize('quality',['Original','Balanced','Maximum compression'])
def test_preserves_text(quality):
    with pymupdf.open() as doc:
        doc.new_page().insert_text((50,50),'{{NAME}} {{ID}}'); pdf=doc.tobytes()
    result=optimize_pdf(pdf,quality)
    assert len(result)<=len(pdf)
    with pymupdf.open(stream=result,filetype='pdf') as doc:
        assert '{{NAME}} {{ID}}' in doc[0].get_text()

def test_invalid_quality():
    with pytest.raises(ValueError): optimize_pdf(b'', 'bad')
