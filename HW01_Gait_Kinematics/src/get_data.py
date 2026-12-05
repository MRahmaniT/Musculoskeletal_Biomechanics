"""Download Van der Zee Level 1 C3D archive or extract a matched pair.
No synthetic fallback. Select same participant and session static trial.
"""
from pathlib import Path
import argparse,json,re,shutil,urllib.request,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data/raw'; RAW.mkdir(parents=True,exist_ok=True)
API='https://api.figshare.com/v2/articles/19718500'
def main():
    p=argparse.ArgumentParser(); p.add_argument('--download',action='store_true'); p.add_argument('--archive',type=Path); p.add_argument('--trial'); p.add_argument('--static'); a=p.parse_args(); archive=a.archive
    if a.download:
        with urllib.request.urlopen(API,timeout=60) as r: meta=json.load(r)
        (RAW/'figshare_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8'); files=meta['files']; print([(f['name'],f['size']) for f in files]); candidates=[f for f in files if f['name'].lower().endswith('.zip')]
        if len(candidates)!=1: raise SystemExit('Choose the archive manually: https://doi.org/10.6084/m9.figshare.19718500')
        f=candidates[0]; archive=RAW/Path(f['name']).name
        if not archive.exists() or archive.stat().st_size!=f['size']:
            print('Downloading',f['name'],f['size'],'bytes'); temp=archive.with_suffix('.partial')
            with urllib.request.urlopen(f['downloadUrl'],timeout=120) as r,temp.open('wb') as dest: shutil.copyfileobj(r,dest)
            if temp.stat().st_size!=f['size']: raise IOError('Download size mismatch')
            if f.get('computed_md5'):
                h=hashlib.md5()
                with temp.open('rb') as f0:
                    for block in iter(lambda:f0.read(2**20),b''): h.update(block)
                if h.hexdigest()!=f['computed_md5']: raise IOError('MD5 mismatch')
            temp.replace(archive)
    if not archive: p.error('Use --download or --archive PATH')
    with zipfile.ZipFile(archive) as z:
        names=[n for n in z.namelist() if n.lower().endswith('.c3d')]; (RAW/'archive_members.txt').write_text('\n'.join(names),encoding='utf-8')
        if not (a.trial and a.static):
            preferred=[n for n in names if re.search(r'(?:trial[_ -]?20)(?:\D|$)',Path(n).stem,re.I)]; stat=[n for n in names if re.search('static|standing|calibration',Path(n).stem,re.I)]
            print('Trial 20 candidates:',*preferred,sep='\n'); print('Static candidates:',*stat,sep='\n'); print('All members:',RAW/'archive_members.txt'); print('Select exact matching participant pair with --archive ... --trial "..." --static "..."'); return
        if a.trial==a.static or a.trial not in names or a.static not in names: p.error('Choose two different exact C3D member names')
        for member in [a.trial,a.static]:
            dest=RAW/Path(member).name
            with z.open(member) as r,dest.open('wb') as w: shutil.copyfileobj(r,w)
            print(dest)
        (RAW/'selection.json').write_text(json.dumps(dict(archive=archive.name,walk=a.trial,static=a.static,source='https://doi.org/10.6084/m9.figshare.19718500'),indent=2),encoding='utf-8')
if __name__=='__main__': main()
