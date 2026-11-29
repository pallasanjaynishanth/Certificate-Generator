import streamlit as st
from components.sample_resources import sample_resources
from core.certificate_generator import create_certificate_preview

def render_welcome():
    st.markdown('<div class="hero"><small>CERTIFICATE AUTOMATION WORKSPACE</small><h1>Design once. Generate hundreds.</h1><p>Welcome to Certify Studio. Create personalized certificates from a PDF and a participant spreadsheet.</p></div>',unsafe_allow_html=True)
    st.button('Get started',type='primary',on_click=lambda: st.session_state.update(page='Workspace'))
    for col, label, value in zip(st.columns(3),['Measured speedup','Automated tests passed','Paid APIs required'],['5×','143','None']):
        col.metric(label,value)
    st.caption('Baseline: 10 certificates in approximately 2 seconds on the development laptop; results vary.')
    st.subheader('How to use Certify Studio')
    steps=[('01 · Prepare your template','In Canva, add {{NAME}} and {{ID}} exactly once each. Export a single-page searchable PDF without flattening or crop marks.'),('02 · Prepare your spreadsheet','Use Participant Name and Certificate ID columns. Each ID must be unique. Preserve leading zeros by formatting IDs as text.'),('03 · Customize and preview','Use the Smart Font Engine to find matching fonts, or upload an authorized TTF/OTF font. Adjust the horizontal text area and minimum size. Check the live preview.'),('04 · Generate and download','Generate all certificates and download the ZIP. Individual PDF filenames use participant names; duplicate names receive numbered suffixes.')]
    for i in range(0,4,2):
        for col,(title,body) in zip(st.columns(2),steps[i:i+2]):
            with col.container(border=True):
                st.markdown('**'+title+'**'); st.write(body)
    st.subheader('Example: Alex Morgan')
    st.table({'Participant Name':['Alex Morgan'],'Certificate ID':['DEMO001']})
    try:
        resources=sample_resources()
        a,b=st.columns(2)
        a.image(create_certificate_preview(resources['Sample_Template.pdf']),caption='Original template')
        b.image(create_certificate_preview(resources['Alex Morgan.pdf']),caption='Personalized certificate')
    except Exception as e:
        st.error('Sample preview is temporarily unavailable.')
    render_resources()

def render_resources():
    st.subheader('Sample files')
    try:
        resources=sample_resources()
        mime={'pdf':'application/pdf','xlsx':'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet','csv':'text/csv','zip':'application/zip'}
        for name,data in resources.items():
            st.download_button(name,data,file_name=name,mime=mime[name.rsplit('.',1)[-1]],on_click='ignore',key='sample_'+name)
    except Exception as e:
        st.error('Sample resources are temporarily unavailable.')

def render_help():
    st.title('Help & FAQ')
    for q,a in [('Why are placeholders not detected?','Export a searchable, unflattened PDF with exactly one {{NAME}} and one {{ID}}.'),('Why does the font look different?','The Smart Font Engine searches for matching fonts. You can also upload an authorized font file.'),('What if a participant name does not fit?','Widen the safe text area or reduce the minimum font size. Check the preview.'),('Can names repeat?','Yes. IDs must be unique; duplicate filenames receive suffixes.'),('Why is a ZIP large?','Choose Original, Balanced or Maximum compression. Large batches can use split ZIP archives.'),('Is my data stored?','The app processes uploads in session memory and temporarily stores generated archives on the server. Finished archives expire automatically. Hosting infrastructure may have its own policies.')]:
        with st.expander(q): st.write(a)
