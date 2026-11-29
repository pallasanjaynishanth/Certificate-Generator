import io
import zipfile
import pandas as pd
import pymupdf
import streamlit as st
from core.font_manager import load_fallback_font
from core.certificate_generator import generate_certificate

REFERENCE_NAME = 'Alex Morgan'
REFERENCE_ID = 'DEMO001'

@st.cache_data(show_spinner=False)
def sample_resources():
    data = pd.DataFrame({'Participant Name': [REFERENCE_NAME], 'Certificate ID': [REFERENCE_ID]})
    excel = io.BytesIO()
    data.to_excel(excel, index=False, engine='openpyxl')
    with pymupdf.open() as doc:
        page = doc.new_page(width=842, height=595)
        page.draw_rect(page.rect, color=None, fill=(.99,.98,.95))
        page.draw_rect(pymupdf.Rect(22,22,820,573), color=(.65,.48,.2), width=2)
        def centered(text, y, size, font='helv', color=(.08,.15,.3)):
            width = pymupdf.get_text_length(text, fontname=font, fontsize=size)
            page.insert_text(((842-width)/2,y),text,fontname=font,fontsize=size,color=color)
        centered('CERTIFY STUDIO',90,18)
        centered('CERTIFICATE OF PARTICIPATION',155,30)
        centered('This certificate is proudly presented to',215,16)
        centered('{{NAME}}',300,40,'tibo',(.65,.35,.12))
        page.draw_line((150,320),(692,320),color=(.65,.48,.2))
        centered('In recognition of successful participation',380,16)
        page.insert_text((70,510),'Certificate ID:',fontsize=14)
        page.insert_text((180,510),'{{ID}}',fontsize=14)
        template = doc.tobytes(garbage=4,deflate=True)
    configs = {'{{NAME}}': {'font_info':load_fallback_font('Times Bold'),'left':150,'right':692,'alignment':'center','min_size':8}, '{{ID}}': {'font_info':load_fallback_font('Helvetica'),'left':180,'right':400,'alignment':'left','min_size':8}}
    result = generate_certificate(template,REFERENCE_NAME,REFERENCE_ID,configs)
    archive = io.BytesIO()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        z.writestr(result['filename'],result['pdf_bytes'])
    return {'Sample_Template.pdf':template,'Sample_Participants.xlsx':excel.getvalue(),'Sample_Participants.csv':data.to_csv(index=False).encode('utf-8-sig'),result['filename']:result['pdf_bytes'],'Sample_Certificates.zip':archive.getvalue()}
