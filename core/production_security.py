import io, os, shutil, tempfile, threading, time, zipfile
from pathlib import Path
from contextlib import contextmanager
from xml.etree import ElementTree

MIB=1024**2
MAX_ROWS=2000
TTL=3600
ROOT=Path(tempfile.mkdtemp(prefix='certify-private-'))
LOCK=threading.RLock()
SLOTS=threading.BoundedSemaphore(2)
JOBS={}

class SecurityError(ValueError): pass

def validate_upload(data, kind):
    limits={'pdf':20,'xlsx':10,'csv':10,'font':10}
    if kind not in limits or not data or len(data)>limits[kind]*MIB:
        raise SecurityError('Unsupported, empty or oversized upload.')
    if kind=='pdf' and not data.startswith(b'%PDF-'):
        raise SecurityError('Invalid PDF signature.')
    if kind=='font' and data[:4] not in (b'OTTO',b'\x00\x01\x00\x00',b'true'):
        raise SecurityError('Invalid font signature.')
    if kind=='csv':
        try: text=data.decode('utf-8-sig')
        except UnicodeError: raise SecurityError('CSV must use UTF-8.') from None
        if '\x00' in text: raise SecurityError('Invalid CSV content.')
    if kind=='xlsx':
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                entries=z.infolist(); names={x.filename for x in entries}
                if len(entries)>1000 or len(names)!=len(entries) or sum(x.file_size for x in entries)>64*MIB or any(x.flag_bits&1 or x.file_size>32*MIB or '..' in Path(x.filename).parts or '\\' in x.filename or x.filename.startswith('/') for x in entries):
                    raise SecurityError('Spreadsheet archive exceeds safety limits.')
                if not {'[Content_Types].xml','xl/workbook.xml'}<=names: raise SecurityError('Invalid XLSX structure.')
                if any('vbaproject' in n.lower() or n.startswith('xl/externalLinks/') for n in names): raise SecurityError('Macros and external workbook links are not supported.')
                for n in names:
                    if n.endswith(('.xml','.rels')):
                        raw=z.read(n)
                        if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper() or b'\x00' in raw: raise SecurityError('Unsupported XML content.')
                        if n.startswith('xl/worksheets/') and n.endswith('.xml'):
                            root=ElementTree.fromstring(raw)
                            for node in root.iter():
                                if node.tag.rsplit('}',1)[-1]=='row' and int(node.get('r','1'))>MAX_ROWS+1: raise SecurityError('Maximum 2000 participant rows.')
                                if node.tag.rsplit('}',1)[-1]=='dimension':
                                    import re
                                    ref=node.get('ref',''); cells=re.findall(r'([A-Z]+)(\d+)',ref)
                                    for col,row in cells:
                                        if int(row)>MAX_ROWS+1 or len(col)>2: raise SecurityError('Spreadsheet dimensions exceed limits.')
        except (zipfile.BadZipFile, ElementTree.ParseError, RuntimeError, ValueError) as e:
            if isinstance(e,SecurityError): raise
            raise SecurityError('Invalid spreadsheet archive.') from None
    return data

def validate_pdf(data):
    import pymupdf
    validate_upload(data,'pdf')
    with pymupdf.open(stream=data,filetype='pdf') as d:
        if d.needs_pass or d.page_count!=1: raise SecurityError('Use an unencrypted single-page PDF.')
        p=d[0]
        if max(p.rect.width,p.rect.height)>2000 or min(p.rect.width,p.rect.height)<1 or d.xref_length()>10000: raise SecurityError('PDF dimensions or complexity exceed limits.')
        if d.embfile_count() or p.first_widget or p.get_links(): raise SecurityError('Remove attachments, form fields and links from the PDF.')
        for x in range(1,d.xref_length()):
            obj=d.xref_object(x)
            if any(k in obj for k in ('/JavaScript','/Launch','/OpenAction','/RichMedia','/EmbeddedFile','/AA ')): raise SecurityError('Active PDF content is not supported.')
        for img in p.get_images(full=True):
            if img[2]*img[3]>40_000_000: raise SecurityError('PDF image exceeds pixel limit.')
    return data

@contextmanager
def generation_slot():
    if not SLOTS.acquire(blocking=False): raise SecurityError('Server busy. Please try again shortly.')
    try: yield
    finally: SLOTS.release()

class PrivateJob:
    def __init__(self):
        with LOCK:
            self.name=tempfile.mkdtemp(dir=ROOT,prefix='job-'); JOBS[self.name]=None
    def finish(self):
        with LOCK:
            if self.name in JOBS: JOBS[self.name]=time.monotonic()+TTL
    def cleanup(self):
        with LOCK:
            shutil.rmtree(self.name,ignore_errors=True); JOBS.pop(self.name,None)
    def read(self,path,limit):
        with LOCK:
            p=Path(path)
            if self.name not in JOBS or JOBS[self.name] is None or JOBS[self.name]<=time.monotonic() or p.parent!=Path(self.name) or p.is_symlink() or not p.is_file() or p.stat().st_size>limit: raise SecurityError('Archive expired or unavailable. Generate again.')
            return p.read_bytes()

def sweep():
    with LOCK:
        for name,expiry in list(JOBS.items()):
            if expiry is not None and expiry<=time.monotonic():
                shutil.rmtree(name,ignore_errors=True); JOBS.pop(name,None)

def worker():
    while True:
        time.sleep(300); sweep()

threading.Thread(target=worker,daemon=True,name='certify-cleanup').start()
