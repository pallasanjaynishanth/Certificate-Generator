import pytest
from core import smart_font_engine as engine

@pytest.mark.parametrize('name', ['Pacifico-Regular','GlacialIndifference-Bold','GlacialIndifference-Italic','GlacialIndifference-Regular'])
def test_local_fonts(name, monkeypatch):
    if name.startswith("GlacialIndifference"):
        fixture = (
            engine.ROOT
            / "library"
            / "glacial-indifference"
            / (name + ".otf")
        )
        if not fixture.is_file():
            pytest.skip(
                "Optional authorized Glacial Indifference font not installed"
            )

    monkeypatch.setattr(engine,'extract_embedded_font',lambda *a:None)
    result=engine.resolve_smart_font(b'',name,'Sanjay Nishanth ARVR011',allow_online=False)
    assert result['source']=='Built-in font library'
    assert not engine.find_missing_characters(result['font'],'Sanjay Nishanth ARVR011')

def test_subset_prefix():
    assert engine.canonical('ABCDEF+Pacifico-Regular')==engine.canonical('Pacifico')

def test_no_silent_fallback(tmp_path,monkeypatch):
    monkeypatch.setattr(engine,'extract_embedded_font',lambda *a:None)
    with pytest.raises(ValueError): engine.resolve_smart_font(b'','UnknownFont','Sanjay',root=tmp_path,allow_online=False)

def test_explicit_fallback(tmp_path,monkeypatch):
    monkeypatch.setattr(engine,'extract_embedded_font',lambda *a:None)
    result=engine.resolve_smart_font(b'','UnknownFont','Sanjay',root=tmp_path,allow_online=False,allow_fallback=True)
    assert result['source']=='Standard fallback font'

def test_reject_unapproved_download():
    with pytest.raises(ValueError): engine.download_font('unknown','unknown.ttf')

def test_wrong_style():
    data=(engine.ROOT/'library/pacifico/Pacifico-Regular.ttf').read_bytes()
    with pytest.raises(ValueError): engine.checked_font(data,'Pacifico-Bold','Sanjay','test')

def test_manual_override():
    data=(engine.ROOT/'library/pacifico/Pacifico-Regular.ttf').read_bytes()
    result=engine.resolve_smart_font(b'','UnknownFont','Sanjay',custom_font_bytes=data)
    assert result['source']=='Custom uploaded font'

def test_cache(tmp_path,monkeypatch):
    monkeypatch.setattr(engine,'extract_embedded_font',lambda *a:None)
    data=(engine.ROOT/'library/pacifico/Pacifico-Regular.ttf').read_bytes()
    monkeypatch.setattr(engine,'download_font',lambda *a:(data,b'SIL OPEN FONT LICENSE'))
    first=engine.resolve_smart_font(b'','Pacifico','Sanjay',root=tmp_path)
    second=engine.resolve_smart_font(b'','Pacifico','Sanjay',root=tmp_path,allow_online=False)
    assert first['source']=='Downloaded open-source font'
    assert second['source']=='Cached open-source font'
