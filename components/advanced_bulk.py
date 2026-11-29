from core.production_security import PrivateJob, generation_slot, SecurityError
import time
import streamlit as st
from core.pdf_optimization import optimize_pdf, QUALITIES
from core.disk_bulk import generate_disk_bulk, MAX_DOWNLOAD
from components.bulk_generation import create_bulk_signature, clear_bulk_results


def clear_advanced_results():
    job = st.session_state.pop('advanced_job', None)
    if job:
        job.cleanup()
    for key in ('advanced_result', 'advanced_signature', 'advanced_part'):
        st.session_state.pop(key, None)


def render_advanced_bulk(pdf, data, configs):
    st.subheader('Bulk certificate generation')
    quality = st.radio('PDF quality', list(QUALITIES), horizontal=True)
    st.caption({'Original': 'Preserve original image quality.', 'Balanced': 'Reduce oversized images for digital distribution.', 'Maximum compression': 'Prioritize smaller files; inspect output quality.'}[quality])
    mode = st.radio('Download format', ['Single ZIP', 'Split ZIP'], horizontal=True)
    split = mode == 'Split ZIP'
    part_mib = st.selectbox('Maximum ZIP part size (MiB)', [16, 32, 64, 128], index=1) if split else 128
    st.caption('Single ZIP supports up to 128 MiB. Choose Split ZIP for larger jobs.')
    signature = create_bulk_signature(pdf, data, configs) + repr((quality, mode, part_mib))
    if st.session_state.get('advanced_signature') != signature:
        clear_advanced_results()
    if st.button('Generate certificates', type='primary'):
        clear_advanced_results()
        job = None
        bar = st.progress(0.0)
        start = time.perf_counter()
        try:
            with generation_slot():
                job = PrivateJob()
                optimized = optimize_pdf(pdf, quality)
                result = generate_disk_bulk(optimized, data, configs, job.name, lambda i,n: bar.progress(float(i/n)), split=split, part_limit=part_mib*1024**2)
                job.finish()
            result['seconds'] = time.perf_counter()-start
            bar.progress(1.0)
            bar.empty()
            st.session_state['advanced_job'] = job
            st.session_state['advanced_result'] = result
            st.session_state['advanced_signature'] = signature
        except Exception as exc:
            bar.empty()
            if job: job.cleanup()
            st.error(str(exc) if isinstance(exc, SecurityError) else "Generation failed. Check settings, available space or choose smaller ZIP parts.")
            return
    result = st.session_state.get('advanced_result')
    if not result:
        return
    count = result['successful_count']
    failures = len(result['failed'])
    total = len(data)
    st.progress(1.0, text='Processing complete')
    cols = st.columns(4)
    cols[0].metric('Generated', f'{count}/{total}')
    cols[1].metric('Success rate', f'{100*count/total:.1f}%')
    cols[2].metric('Generation time', f"{result['seconds']:.2f} s")
    cols[3].metric('ZIP size', f"{result['bytes']/1024**2:.2f} MiB")
    if failures:
        st.warning(f'{failures} certificates failed.')
        st.dataframe([{'row': r['row'], 'error': 'Certificate could not be generated'} for r in result['failed']])
    elif count:
        st.success('All certificates generated successfully.')
    parts = result['parts']
    if any(not p.is_file() for p in parts):
        clear_advanced_results(); st.info('Archives expired. Generate again.'); return
    if parts:
        selected = parts[0] if len(parts)==1 else st.selectbox('Choose ZIP part', parts, format_func=lambda p: f'{p.name} ({p.stat().st_size/1024**2:.2f} MiB)', key='advanced_part')
        if selected.is_file() and selected.stat().st_size <= MAX_DOWNLOAD:
            try:
                st.download_button('Download ZIP' if len(parts)==1 else 'Download selected ZIP', data=st.session_state['advanced_job'].read(selected, MAX_DOWNLOAD), file_name=selected.name, mime='application/zip', on_click='ignore')
            except (SecurityError, OSError):
                clear_advanced_results()
                st.info('Archive expired. Generate again.')
                return
        else:
            st.error('Archive unavailable or exceeds download limit. Generate again.')
    if st.button('Delete temporary archives'):
        clear_advanced_results()
        st.rerun()
