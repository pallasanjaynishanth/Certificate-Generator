import pymupdf

QUALITIES={'Original':None,'Balanced':(200,85),'Maximum compression':(120,65)}

def optimize_pdf(pdf,quality='Original'):
    if quality not in QUALITIES: raise ValueError('Unknown quality')
    with pymupdf.open(stream=pdf,filetype='pdf') as doc:
        if doc.needs_pass or len(doc)!=1: raise ValueError('Expected one unlocked page')
        before=doc[0].get_text(); rect=doc[0].rect
        if QUALITIES[quality]:
            if not hasattr(doc,'rewrite_images'): raise RuntimeError('This PyMuPDF version does not support image rewriting')
            dpi,q=QUALITIES[quality]
            doc.rewrite_images(dpi_threshold=dpi+20,dpi_target=dpi,quality=q,bitonal=False)
        result=doc.tobytes(garbage=4,deflate=True)
    with pymupdf.open(stream=result,filetype='pdf') as check:
        if check[0].get_text()!=before or check[0].rect!=rect: raise ValueError('Optimization changed text or geometry')
        check[0].get_pixmap(matrix=pymupdf.Matrix(.5,.5))
    return result if len(result)<len(pdf) else pdf
