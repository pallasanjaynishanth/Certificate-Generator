from core.font_catalog import CATALOG
from core.smart_font_engine import install_font, ROOT

def main():
    seen=set()
    for name, entry in CATALOG.items():
        if entry in seen: continue
        seen.add(entry)
        try:
            install_font(name, ROOT/'library')
            print('OK:',name)
        except Exception as exc:
            print('SKIPPED:',name,exc)
if __name__=='__main__': main()
