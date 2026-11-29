import io, zipfile, time
import pytest
from core.production_security import validate_upload, SecurityError, PrivateJob, generation_slot, sweep, JOBS, LOCK

def test_pdf_signature():
    with pytest.raises(SecurityError): validate_upload(b'bad','pdf')
def test_font_signature():
    with pytest.raises(SecurityError): validate_upload(b'bad','font')
def test_csv(): assert validate_upload(b'Name,ID\nA,1','csv')
def test_csv_binary():
    with pytest.raises(SecurityError): validate_upload(b'a\x00','csv')
def test_oversize():
    with pytest.raises(SecurityError): validate_upload(b'x'*(10*1024**2+1),'csv')
def test_bad_xlsx():
    with pytest.raises(SecurityError): validate_upload(b'bad','xlsx')
def test_xlsx_traversal():
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z: z.writestr('../bad','x')
    with pytest.raises(SecurityError): validate_upload(b.getvalue(),'xlsx')
def test_concurrency():
    with generation_slot(),generation_slot():
        with pytest.raises(SecurityError):
            with generation_slot(): pass
    with generation_slot(): pass
def test_cleanup():
    from pathlib import Path
    j=PrivateJob(); p=Path(j.name); j.cleanup(); assert not p.exists()
def test_expiration():
    from pathlib import Path
    j=PrivateJob(); p=Path(j.name); j.finish()
    with LOCK: JOBS[j.name]=time.monotonic()-1
    sweep(); assert not p.exists()
def test_active_not_expired():
    from pathlib import Path
    j=PrivateJob()
    try: sweep(); assert Path(j.name).exists()
    finally: j.cleanup()
def test_cross_job_read():
    from pathlib import Path
    a,b=PrivateJob(),PrivateJob()
    try:
        p=Path(b.name)/'x.zip'; p.write_bytes(b'x'); a.finish(); b.finish()
        with pytest.raises(SecurityError): a.read(p,10)
        assert b.read(p,10)==b'x'
    finally: a.cleanup(); b.cleanup()
