import argparse
import io
import json
import threading
import time
import zipfile
from pathlib import Path

import pandas as pd
import psutil
import pymupdf
from core.disk_bulk import generate_disk_bulk
from core.pdf_optimization import optimize_pdf, QUALITIES
import tempfile
from core.template_processor import process_template
from core.smart_font_engine import resolve_smart_font
from core.font_manager import load_fallback_font
from components.sample_resources import sample_resources


def dataset(n):
    return pd.DataFrame({'Participant Name': ['Sanjay Nishanth' if i == 0 else f'Sanjay Nishanth {i+1:04d}' for i in range(n)], 'Certificate ID': [f'ARVR{i+11:06d}' if i else 'ARVR011' for i in range(n)]})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--template', type=Path)
    parser.add_argument('--sizes', nargs='+', type=int, default=[10,100,500,1000])
    parser.add_argument('--name-left', type=float)
    parser.add_argument('--name-right', type=float)
    parser.add_argument('--id-left', type=float)
    parser.add_argument('--id-right', type=float)
    parser.add_argument('--name-font', type=Path)
    parser.add_argument('--id-font', type=Path)
    parser.add_argument('--full-render', action='store_true')
    parser.add_argument('--max-zip-mb', type=float, default=512)
    parser.add_argument('--quality', choices=list(QUALITIES), default='Original')
    args = parser.parse_args()
    if any(n <= 0 for n in args.sizes): parser.error('Sizes must be positive')
    pdf = args.template.read_bytes() if args.template else sample_resources()['Sample_Template.pdf']
    analysis = process_template(pdf)
    if not analysis['validation']['ready']: raise ValueError(analysis['validation'])
    data = dataset(max(args.sizes))
    configs = {}
    for token, col, left, right, fontpath, fallback, align in [
        ('{{NAME}}','Participant Name',args.name_left,args.name_right,args.name_font,'Times Bold','center'),
        ('{{ID}}','Certificate ID',args.id_left,args.id_right,args.id_font,'Helvetica','left')]:
        d = analysis['advanced_placeholders'][token][0]
        if args.template:
            if left is None or right is None: parser.error('Provide all four boundaries for a custom template')
            font = resolve_smart_font(pdf_bytes=pdf, detected_font=d['font'], sample_text=' '.join(data[col]), custom_font_bytes=fontpath.read_bytes() if fontpath else None)
        else:
            font = load_fallback_font(fallback)
            left,right = (150,692) if token == '{{NAME}}' else (180,400)
        configs[token] = dict(font_info=font,left=left,right=right,alignment=align,min_size=min(8,d['font_size']))
    out = Path('reports'); out.mkdir(exist_ok=True)
    stress = Path('sample_data/stress_tests'); stress.mkdir(parents=True,exist_ok=True)
    pdf=optimize_pdf(pdf,args.quality)
    results=[]; process=psutil.Process()
    for n in args.sizes:
        df=dataset(n); df.to_excel(stress/f'participants_{n}.xlsx',index=False)
        baseline=process.memory_info().rss; peak=[baseline]; stop=threading.Event()
        def monitor():
            while not stop.wait(.02): peak[0]=max(peak[0],process.memory_info().rss)
        worker=threading.Thread(target=monitor,daemon=True); worker.start()
        cpu0=process.cpu_times(); start=time.perf_counter()
        try:
            job=tempfile.TemporaryDirectory(prefix="certify-bench-")
            result=generate_disk_bulk(pdf,df,configs,job.name,full_render=args.full_render)
        finally:
            elapsed=time.perf_counter()-start; cpu1=process.cpu_times(); peak[0]=max(peak[0],process.memory_info().rss); stop.set(); worker.join()
        errors=[]
        if result['failed']: errors.append(str(result['failed']))
        if result['successful_count']!=n: errors.append('Count mismatch')
        expected={name+'.pdf':(name,cid) for name,cid in df.itertuples(index=False,name=None)}
        seen=set()
        for part in result['parts']:
            with zipfile.ZipFile(part) as z:
                for filename in z.namelist():
                    if filename in seen or filename not in expected: errors.append('Unexpected filename'); continue
                    seen.add(filename); name,cid=expected[filename]
                    with pymupdf.open(stream=z.read(filename),filetype='pdf') as doc:
                        text=' '.join(doc[0].get_text().split())
                        if name not in text or cid not in text or '{{NAME}}' in text or '{{ID}}' in text: errors.append(f'Content mismatch: {cid}')
        if len(seen)!=n: errors.append('Missing PDFs')
        job.cleanup()
        record=dict(participants=n,status='failed' if errors else 'passed',seconds=round(elapsed,3),pdf_per_second=round(n/elapsed,2),peak_rss_mb=round(peak[0]/1024**2,2),rss_increase_mb=round((peak[0]-baseline)/1024**2,2),cpu_seconds=round(cpu1.user+cpu1.system-cpu0.user-cpu0.system,3),zip_mb=round(result['bytes']/1e6,2),errors=errors)
        results.append(record); print(json.dumps(record),flush=True)
        del result
        (out/'benchmark_disk.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    (out/'benchmark_disk.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    pd.DataFrame(results).to_csv(out/'benchmark_disk.csv',index=False)
    if any(r['status']=='failed' for r in results): raise SystemExit(1)

if __name__=='__main__': main()
