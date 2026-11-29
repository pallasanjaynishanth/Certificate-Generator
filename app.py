from pathlib import Path
import hashlib
from core.production_security import validate_upload, validate_pdf, SecurityError, MAX_ROWS
import streamlit as st
import pandas as pd
from core.template_processor import process_template
from core.excel_processor import get_sheet_names,read_participants,detect_columns,validate_participants
from components.font_settings import render_font_settings
from components.certificate_preview import render_certificate_preview
from components.bulk_generation import render_bulk_generation,clear_bulk_results
from components.advanced_bulk import render_advanced_bulk, clear_advanced_results
from components.welcome import render_welcome,render_resources,render_help

st.set_page_config(page_title='Certify Studio',page_icon='🎓',layout='wide')
css=Path(__file__).parent/'assets'/'style.css'
if css.exists(): st.markdown('<style>'+css.read_text(encoding='utf-8')+'</style>',unsafe_allow_html=True)

def analyze(data): return process_template(data)
def read_data(data,name,sheet): return read_participants(file_bytes=data,filename=name,sheet_name=sheet)

def clear_outputs():
    clear_bulk_results()
    clear_advanced_results()
    for key in ['generated_certificate','certificate_signature']: st.session_state.pop(key,None)

def workspace():
    st.title('Certificate workspace')
    st.caption('Upload → Customize → Preview → Generate')
    st.header('01 · Upload files')
    a,b=st.columns(2)
    with a:
        template=st.file_uploader('Certificate template',type=['pdf'],key='template_uploader')
        st.caption('Searchable single-page PDF with {{NAME}} and {{ID}}.')
    with b:
        participants=st.file_uploader('Participant spreadsheet',type=['xlsx','csv'],key='participant_uploader')
        st.caption('Participant Name and unique Certificate ID.')
    if template is None or participants is None:
        clear_outputs(); st.info('Upload both files to continue.'); return
    pdf=template.getvalue(); data=participants.getvalue()
    digest=hashlib.sha256(pdf).hexdigest()
    if st.session_state.get('active_template')!=digest:
        clear_outputs()
        for key in list(st.session_state):
            if key.startswith(('font_','fallback_','sample_','alignment_','area_','minimum_')): st.session_state.pop(key,None)
        st.session_state.active_template=digest
    try:
        validate_pdf(pdf)
        validate_upload(data, participants.name.rsplit(".",1)[-1].lower())
        result=analyze(pdf)
        if not result['validation']['ready']:
            for error in result['validation']['errors']: st.error(error)
            clear_outputs(); return
        st.success('Template validated.')
        with st.expander('Template analysis'):
            st.image(result['detection_preview']); st.json(result['advanced_placeholders'])
            for warning in result['validation'].get('warnings',[]): st.warning(warning)
        file_key=hashlib.sha256(data).hexdigest()[:16]
        sheet=st.selectbox('Excel sheet',get_sheet_names(data),key='sheet_'+file_key) if participants.name.lower().endswith('.xlsx') else 0
        df=read_data(data,participants.name,sheet)
        if len(df)>MAX_ROWS: raise SecurityError("Maximum 2000 participants.")
        name,idcol=detect_columns(df); options=[None]+df.columns.tolist()
        a,b=st.columns(2)
        mapping_key=file_key+str(sheet)
        name=a.selectbox('Name column',options,index=options.index(name) if name in options else 0,key='name_'+mapping_key)
        idcol=b.selectbox('ID column',options,index=options.index(idcol) if idcol in options else 0,key='id_'+mapping_key)
        if name is None or idcol is None:
            clear_outputs(); st.warning('Select both columns.'); return
        validation=validate_participants(df=df,name_column=name,id_column=idcol)
        for col,label,key in zip(st.columns(3),['Participants','Valid','Invalid'],['total','valid','invalid']): col.metric(label,validation[key])
        if validation['duplicate_names']: st.warning('Repeated names will receive unique filenames.')
        if validation['errors']: st.dataframe(pd.DataFrame(validation['errors']),hide_index=True)
        with st.expander('Participant data'): st.dataframe(validation['all_data'],hide_index=True)
        if not validation['ready']:
            clear_outputs(); st.error('Correct participant data before continuing.'); return
        records=validation['valid_data']
        settings=render_font_settings(pdf,result,records)
        if not settings['ready']:
            clear_outputs(); st.info('Complete both font configurations.'); return
        configs=settings['configurations']
        render_certificate_preview(pdf,records,configs)
        st.header('04 · Generate and download')
        render_advanced_bulk(pdf,records,configs)
    except Exception as e:
        clear_outputs(); st.error(str(e) if isinstance(e,SecurityError) else 'Unable to process these files. Check their format and settings.')

with st.sidebar:
    st.title('Certify Studio')
    st.caption('Certificate automation workspace')
    page=st.radio('Navigation',['Welcome & How to Use','Workspace','Sample Files','Help & FAQ','About'],key='page')
    st.divider(); st.caption('PDF · XLSX · CSV · TTF · OTF')
    st.caption('Version 1.0')
if page=='Welcome & How to Use': render_welcome()
elif page=='Workspace': workspace()
elif page=='Sample Files': render_resources()
elif page=='Help & FAQ': render_help()
else:
    st.title('About Certify Studio'); st.write('Bulk certificate automation using Python, Streamlit and PyMuPDF.'); st.write('Reference participant: Alex Morgan · DEMO001'); st.caption('Supports searchable single-page PDFs with horizontal placeholders. No database or paid API required.')
st.divider(); st.caption('Certify Studio · Design once. Generate hundreds.')
