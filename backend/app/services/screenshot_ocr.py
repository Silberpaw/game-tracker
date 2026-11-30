"""Conservative OCR suggestions; never writes observations."""
import os
import re
import shutil
import subprocess
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

NUMBER = r'\d[\d,]*(?:\.\d+)?\s*[KMBT]?'

def amount(value):
    value = value.strip().upper().replace(',', '').replace(' ', '')
    if not re.fullmatch(r'\d+(?:\.\d+)?[KMBT]?', value):
        raise ValueError('Invalid number')
    factor = {'K':1000,'M':10**6,'B':10**9,'T':10**12}.get(value[-1],1)
    result = Decimal(value[:-1] if factor != 1 else value)*factor
    if result != int(result) or result > 9223372036854775807:
        raise ValueError('Invalid integer')
    return int(result)

def suggestions(text):
    fields = {'total_attributes':'(?:total|overall) attributes','knight_power':'knight power','total_talents':'total talents','state_power':'state power','level':r'(?:level|lv\.)'}
    result = {}
    for key,label in fields.items():
        matches = re.findall(r'\b'+label+r'[ \t]*[:\-]?[ \t]*('+NUMBER+r')',text,re.I)
        if len(matches)==1:
            try: result[key]=str(amount(matches[0]))
            except ValueError: pass
    lower=text.lower()
    kind = 'knights' if any(k in result for k in ('total_attributes','knight_power','total_talents')) else 'players' if 'state_power' in result else 'unknown'
    if 'ranking' in lower: kind='unknown'; result={}
    identity = {}
    owners = re.findall(r'(?m)^\s*\[((?:MS|S)-[0-9]+)\]\s*([^\n]+)', text, re.I)
    if len(owners) == 1 and 'ranking' not in lower:
        identity = {'server': owners[0][0].upper(), 'player': owners[0][1].strip()}
    return {'identity':identity,'kind':kind,'fields':result,'text':text,'warning':'Review all values and select the correct owner. Ranking rows require manual transcription.'}

def knight_name(crop, text):
    # Prefer a known name in either source, without guessing an unknown name.
    known = ('Belisarius', 'Queen Elizabeth', 'Queen Christina', 'Vlad Dracula', 'Antony', 'Shakespeare', 'Copernicus')
    matches = [n for n in known if re.search(r'(?<!\w)'+re.escape(n)+r'(?!\w)', crop+'\n'+text, re.I)]
    if len(matches) == 1:
        return matches[0]
    if not matches and re.fullmatch(r"[A-Za-z][A-Za-z .’'-]{1,59}", crop.strip()):
        return crop.strip()
    return None

def recognize(data):
    if not (data.startswith(b'\x89PNG\r\n\x1a\n') or data.startswith(b'\xff\xd8\xff')):
        raise ValueError('Use PNG or JPEG')
    exe=os.environ.get('CROWN_TESSERACT') or shutil.which('tesseract')
    if not exe: raise RuntimeError('Tesseract not found. Install it and set CROWN_TESSERACT.')
    with TemporaryDirectory() as folder:
        path=Path(folder)/'screenshot'
        path.write_bytes(data)
        try:
            run=subprocess.run([exe,str(path),'stdout','-l','eng','--psm','6'],capture_output=True,timeout=30,check=True)
        except (OSError,subprocess.SubprocessError) as exc:
            raise RuntimeError('Tesseract failed or timed out') from exc
        text = run.stdout.decode('utf-8',errors='replace')[:30000]
        result = suggestions(text)
        if re.search(r'overall attributes|knight power|total talents', text, re.I) and 'ranking' not in text.lower():
            from PIL import Image, ImageOps
            import io
            with Image.open(io.BytesIO(data)) as im:
                if im.width * im.height > 20_000_000:
                    raise ValueError('Image too large')
                im = im.convert('RGB')
                # Public knight profile: normalized coordinates, not fixed pixels.
                if 1.9 < im.height / im.width < 2.4:
                    regions = {'strength_attributes':(.20,.728,.47,.759), 'intellect_attributes':(.65,.728,.90,.759), 'leadership_attributes':(.23,.763,.47,.795), 'charisma_attributes':(.65,.763,.90,.795), 'level':(.21,.698,.324,.72), 'total_attributes':(.64,.695,.81,.72), 'knight_power':(.54,.80,.75,.826), 'total_talents':(.54,.835,.69,.863)}
                    for key, rect in regions.items():
                        if key in result['fields']: continue
                        crop = im.crop(tuple(round(v * (im.width if i%2==0 else im.height)) for i,v in enumerate(rect)))
                        crop = ImageOps.autocontrast(crop.getchannel('B')).resize((crop.width*3,crop.height*3))
                        target = Path(folder)/'crop.png'
                        crop.save(target)
                        try:
                            line = subprocess.run([exe,str(target),'stdout','-l','eng','--psm','7','-c','tessedit_char_whitelist=0123456789.,KMBT'],capture_output=True,timeout=10,check=True).stdout.decode('utf-8',errors='replace').strip()
                            result['text'] += f'\n{key} crop: {line}'
                            if key in ('strength_attributes','intellect_attributes','leadership_attributes','charisma_attributes') and not re.fullmatch(r'\d{1,3}(?:,\d{3}){2,3}|\d{7,12}',line): continue
                            if key in ('total_attributes','total_talents') and not re.search(r'[KMBT]$',line): continue
                            result['fields'][key] = str(amount(line))
                        except (ValueError,OSError,subprocess.SubprocessError): pass
                    result['kind']='knights'
                    crop = im.crop((round(im.width*.35),round(im.height*.548),round(im.width*.65),round(im.height*.568)))
                    crop = ImageOps.autocontrast(ImageOps.grayscale(crop)).resize((crop.width*3,crop.height*3))
                    crop.save(target)
                    try:
                        name = subprocess.run([exe,str(target),'stdout','-l','eng','--psm','7'],capture_output=True,timeout=10,check=True).stdout.decode('utf-8',errors='replace').strip()
                        result['text'] += f'\nknight name crop: {name}'
                        candidate = knight_name(name, text)
                        if candidate: result['identity']['knight']=candidate
                    except (OSError,subprocess.SubprocessError): pass
                    result['warning'] += ' Cropped values assume the public knight profile layout; verify every number.'
        return result
