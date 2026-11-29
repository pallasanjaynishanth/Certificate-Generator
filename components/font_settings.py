import streamlit as st
import pandas as pd
from core.production_security import validate_upload, SecurityError
from core.font_manager import FALLBACK_FONTS, normalize_font_name
from core.smart_font_engine import resolve_smart_font
from core.text_fitter import fit_placeholder
from core.certificate_generator import prepare_text
import pymupdf
from PIL import Image, ImageDraw
import io

def render_font_settings(pdf_bytes, template_result, participant_data=None):
    st.header('02 · Customize certificate')
    st.caption('Match the original font and define a safe horizontal area for each field.')
    configurations = {}
    width=float(template_result['width']); height=float(template_result['height'])
    for token,label,sample,default_alignment in [('{{NAME}}','Participant Name','Sanjay Nishanth','center'),('{{ID}}','Certificate ID','ARVR011','left')]:
        details=template_result['advanced_placeholders'][token][0]
        with st.expander(label,expanded=True):
            st.caption(f"Detected: {details['font']} · {details['font_size']:.2f} pt · {details['font_color']}")
            online=st.checkbox('Automatically retrieve open-source fonts',value=True,key=f'online_{token}')
            with st.expander('Optional manual font override'):
                uploaded=st.file_uploader('Upload licensed font (optional)',type=['ttf','otf'],key=f'font_{token}')
            allow=st.checkbox('Allow a substitute font',key=f'fallback_{token}')
            fallback=st.selectbox('Substitute font',list(FALLBACK_FONTS),disabled=not allow,key=f'fallback_name_{token}')
            sample=st.text_input('Reference text',sample,key=f'sample_{token}')
            alignment=st.selectbox('Alignment',['left','center','right'],index=1 if default_alignment=='center' else 0,key=f'alignment_{token}')
            left0=max(0.,min(width,float(details['bbox']['x0']))); right0=max(left0,min(width,float(details['bbox']['x1'])))
            left,right=st.slider('Safe horizontal text area (pt)',0.,width,(left0,right0),step=.1,key=f'area_{token}')
            original=float(details['font_size'])
            minimum=st.number_input('Minimum font size (pt)',min_value=min(1.,original),max_value=original,value=min(8.,original),key=f'minimum_{token}')
            # Visual guide uses the same PDF coordinate system as the fitter.
            im=Image.open(io.BytesIO(template_result['preview'])).convert('RGB'); draw=ImageDraw.Draw(im)
            sx=im.width/width; sy=im.height/height
            draw.rectangle((left*sx,details['bbox']['y0']*sy,right*sx,details['bbox']['y1']*sy),outline='#4F46E5',width=3)
            st.image(im,caption='Indigo outline: selected horizontal area (original vertical position).',width=500)
            try:
                values=[] if participant_data is None else participant_data[label].astype(str).tolist()
                info=resolve_smart_font(allow_online=online,pdf_bytes=pdf_bytes,detected_font=details['font'],sample_text=sample+''.join(values),custom_font_bytes=validate_upload(uploaded.getvalue(), "font") if uploaded else None,fallback_name=fallback,allow_fallback=allow)
                config={'font_info':info,'left':left,'right':right,'alignment':alignment,'min_size':minimum}
                rect=pymupdf.Rect(0,0,width,height)
                fitted=prepare_text(sample,details,config,rect)
                st.success(f"Selected: {info['font_name']} · {info['source']}")
                if info['source']=='Standard fallback font' or normalize_font_name(info['font_name'])!=normalize_font_name(details['font']):
                    st.warning('Selected font may differ from the original. Check the preview.')
                a,b=st.columns(2); a.metric('Original size',f'{original:.2f} pt'); b.metric('Reference fitted size',f"{fitted['font_size']:.2f} pt")
                failures=[]
                for i,value in enumerate(values,1):
                    try: prepare_text(value,details,config,rect)
                    except ValueError as e: failures.append({'Record':i,'Text':value,'Error':str(e)})
                if failures:
                    st.error(f'{len(failures)} records cannot fit.'); st.dataframe(pd.DataFrame(failures),hide_index=True)
                else:
                    config['sample_result']=fitted; configurations[token]=config
                with st.expander('Technical placement details'): st.json(fitted)
            except Exception as e: st.error(str(e) if isinstance(e, (ValueError, SecurityError)) else "Font processing failed.")
    return {'ready':len(configurations)==2,'configurations':configurations}
