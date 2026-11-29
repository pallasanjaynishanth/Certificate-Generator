import hashlib
import streamlit as st
from core.certificate_generator import generate_certificate, create_certificate_preview
from components.bulk_generation import create_bulk_signature

def original_preview(pdf_bytes):
    return create_certificate_preview(pdf_bytes)

def render_certificate_preview(pdf_bytes, participant_data, font_configurations):
    st.header('03 · Live preview')
    if participant_data.empty: return
    records=participant_data.reset_index(drop=True)
    key='preview_index_'+hashlib.sha256(records.to_json().encode()).hexdigest()[:16]
    if key not in st.session_state: st.session_state[key]=0
    a,b,c=st.columns([1,5,1])
    def move(delta): st.session_state[key]=max(0,min(len(records)-1,st.session_state[key]+delta))
    a.button('Previous',on_click=move,args=(-1,),disabled=st.session_state[key]==0)
    c.button('Next',on_click=move,args=(1,),disabled=st.session_state[key]==len(records)-1)
    index=b.selectbox('Participant',range(len(records)),format_func=lambda i:f"{records.iloc[i]['Participant Name']} | {records.iloc[i]['Certificate ID']}",key=key)
    row=records.iloc[index]; name=str(row['Participant Name']); cert_id=str(row['Certificate ID'])
    signature=create_bulk_signature(pdf_bytes,records.iloc[[index]],font_configurations)
    live=st.toggle('Automatically refresh preview',value=True,key='live_preview')
    if st.session_state.get('certificate_signature')!=signature:
        st.session_state.pop('generated_certificate',None)
    if st.button('Refresh preview') or (live and 'generated_certificate' not in st.session_state):
        try:
            with st.spinner('Preparing preview…'):
                result=generate_certificate(pdf_bytes,name,cert_id,font_configurations)
                result['preview']=create_certificate_preview(result['pdf_bytes'])
                st.session_state.update(generated_certificate=result,certificate_signature=signature)
        except Exception as e:
            st.session_state.pop('generated_certificate',None); st.error("Preview generation failed. Check font and text settings.")
    generated=st.session_state.get('generated_certificate')
    a,b=st.columns(2)
    a.image(original_preview(pdf_bytes),caption='Original template')
    if generated:
        b.image(generated['preview'],caption='Personalized certificate')
        st.download_button('Download '+generated['filename'],generated['pdf_bytes'],file_name=generated['filename'],mime='application/pdf',on_click='ignore')
        with st.expander('Validation and text fitting'):
            st.json(generated['validation']); st.json(generated['text_fitting'])
    else: b.info('Refresh to see the personalized certificate.')
