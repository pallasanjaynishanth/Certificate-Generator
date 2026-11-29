import zipfile, shutil
from pathlib import Path
from core.fast_certificate_generator import prepare_certificate_template, generate_fast_certificate
from core.bulk_generator import validate_bulk_input

MAX_PART=32*1024**2
MAX_TOTAL=5*1024**3
MAX_ROWS=2000
MAX_DOWNLOAD=128*1024**2

def generate_disk_bulk(pdf,data,configs,folder,progress=None,full_render=False, *, split=True, part_limit=MAX_PART):
    if not split: part_limit=MAX_DOWNLOAD
    if not isinstance(part_limit,int) or not 0<part_limit<=MAX_DOWNLOAD: raise ValueError("Invalid archive size limit")
    validate_bulk_input(data)
    if len(data)>MAX_ROWS: raise ValueError('Maximum 2000 participants per job')
    folder=Path(folder); folder.mkdir(exist_ok=True,parents=True)
    if any(folder.iterdir()): raise ValueError('Job folder must be empty')
    prepared=prepare_certificate_template(pdf); used=set(); parts=[]; failed=[]; total=0; count=0; z=None; size=0
    try:
        for i,(name,cid) in enumerate(data[['Participant Name','Certificate ID']].itertuples(index=False,name=None),1):
            try:
                item=generate_fast_certificate(prepared,name,cid,configs,used_filenames=used,render_check=full_render or count==0)
                payload=item['pdf_bytes']; filename=item['filename']; cost=len(payload)+1024+4*len(filename.encode('utf-8'))

            except Exception as exc:
                failed.append({'row':i,'error':str(exc)})
                if progress: progress(i,len(data))
                continue
            if cost>part_limit: raise ValueError('Single PDF exceeds archive size limit; choose a larger part size or compression')
            if total+cost>MAX_TOTAL: raise ValueError('Job exceeds total archive limit')
            if shutil.disk_usage(folder).free<cost+128*1024**2: raise OSError('Insufficient temporary disk space')
            if not split and size+cost>part_limit: raise ValueError("Single ZIP exceeds 128 MiB. Select Split ZIP and generate again.")
            if z is None or size+cost>part_limit:
                if z: z.close()
                path=folder/(f'certificates_{len(parts)+1:03d}.zip' if split else 'certificates.zip'); parts.append(path); z=zipfile.ZipFile(path,'w',compression=zipfile.ZIP_STORED); size=0
            z.writestr(filename,payload); size+=cost; total+=cost; count+=1
            if progress: progress(i,len(data))
        if z: z.close(); z=None
        for path in parts:
            with zipfile.ZipFile(path) as archive:
                if archive.testzip() is not None or path.stat().st_size>part_limit: raise ValueError('Archive verification failed')
        return {'parts':parts,'successful_count':count,'failed':failed,'bytes':sum(p.stat().st_size for p in parts)}
    except BaseException:
        if z: z.close()
        for path in parts: path.unlink(missing_ok=True)
        raise
