from pathlib import Path
from io import BytesIO
from urllib.request import urlopen
from functools import lru_cache
import os
import tempfile
from fontTools.ttLib import TTFont
from core.font_manager import (normalize_font_name, extract_embedded_font,
    load_custom_font, load_fallback_font, find_missing_characters)
from core.font_catalog import CATALOG

ROOT = Path(__file__).resolve().parents[1] / 'assets' / 'fonts'
BASE = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
LIMIT = 12 * 1024 * 1024

def canonical(name):
    key = normalize_font_name(name)
    return key[:-7] if key.endswith('regular') else key

def font_names(data):
    with TTFont(BytesIO(data)) as font:
        names = font['name']
        result = {canonical(n.toUnicode()) for n in names.names if n.nameID in (4,6)}
        for family_id, style_id in ((1,2),(16,17)):
            family, style = names.getDebugName(family_id), names.getDebugName(style_id)
            if family and style:
                result.add(canonical(family + style))
        return result

def checked_font(data, detected, text, source, exact=True):
    if exact and canonical(detected) not in font_names(data):
        raise ValueError('Font family or style does not match.')
    info = load_custom_font(data)
    missing = find_missing_characters(info['font'], text)
    if missing:
        raise ValueError('Font lacks required characters: ' + ', '.join(sorted(set(missing))))
    info['source'] = source
    return info

def fetch(url, limit):
    with urlopen(url, timeout=5) as response:
        data = response.read(limit+1)
    if not data or len(data)>limit:
        raise ValueError('Invalid download size.')
    return data

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data); temp = f.name
    try: os.replace(temp, path)
    finally:
        if os.path.exists(temp): os.unlink(temp)

@lru_cache(maxsize=64)
def download_font(folder, filename):
    # Only allow catalog entries, never arbitrary user URLs.
    if (folder, filename) not in CATALOG.values():
        raise ValueError('Font is not in the approved catalog.')
    data = fetch(BASE+folder+'/'+filename, LIMIT)
    license_data = fetch(BASE+folder+'/OFL.txt', 128*1024)
    if b'SIL OPEN FONT LICENSE' not in license_data.upper():
        raise ValueError('Expected OFL license not found.')
    return data, license_data

def install_font(detected, destination, text='Sanjay Nishanth ARVR011'):
    entry = CATALOG.get(normalize_font_name(detected)) or CATALOG.get(canonical(detected))
    if not entry: raise ValueError('Font is not in the online catalog.')
    folder, filename = entry
    data, license_data = download_font(folder, filename)
    info = checked_font(data, detected, text, 'Downloaded open-source font')
    target = Path(destination)/folder
    atomic_write(target/'OFL.txt', license_data)
    atomic_write(target/filename, data)
    return info

def resolve_smart_font(pdf_bytes, detected_font, sample_text, custom_font_bytes=None,
                       fallback_name='Helvetica', allow_fallback=False, allow_online=True,
                       root=ROOT):
    if custom_font_bytes is not None:
        return checked_font(custom_font_bytes, detected_font, sample_text, 'Custom uploaded font', exact=False)
    embedded = extract_embedded_font(pdf_bytes, detected_font)
    if embedded and not find_missing_characters(embedded['font'], sample_text):
        return embedded
    root = Path(root)
    for directory, source in [('library','Built-in font library'),('cache','Cached open-source font')]:
        for path in sorted((root/directory).rglob('*')):
            if path.suffix.lower() not in ('.ttf','.otf'): continue
            try:
                if path.stat().st_size > LIMIT: continue
                return checked_font(path.read_bytes(), detected_font, sample_text, source)
            except Exception: continue
    reason = ''
    if allow_online:
        try: return install_font(detected_font, root/'cache', sample_text)
        except Exception as exc: reason = str(exc)
    if allow_fallback:
        info = load_fallback_font(fallback_name)
        if not find_missing_characters(info['font'], sample_text): return info
        raise ValueError('The selected substitute lacks required characters.')
    raise ValueError('No matching font with full character coverage. Upload a licensed font or approve a substitute.' + (' Online lookup: '+reason if reason else ''))
