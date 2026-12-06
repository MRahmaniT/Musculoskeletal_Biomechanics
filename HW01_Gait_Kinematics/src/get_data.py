"""Download Van der Zee Level 1 C3D archive or extract a matched pair.
No synthetic fallback. Select same participant and session static trial.
"""
from pathlib import Path
import argparse,io,json,re,shutil,urllib.request,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data/raw'; RAW.mkdir(parents=True,exist_ok=True)
API='https://api.figshare.com/v2/articles/19718500'


class RemoteArchive(io.RawIOBase):
    """Seekable access to the published ZIP using validated HTTP byte ranges."""

    def __init__(self, url, size):
        self.url = url
        self.size = size
        self.position = 0
        self.requested_bytes = 0

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.position, io.SEEK_END: self.size}[whence]
        if base + offset < 0:
            raise OSError('Cannot seek before the archive')
        self.position = base + offset
        return self.position

    def read(self, size=-1):
        available = max(0, self.size - self.position)
        length = available if size < 0 else min(available, size)
        if not length:
            return b''
        start = self.position
        end = start + length - 1
        request = urllib.request.Request(self.url, headers={'Range': f'bytes={start}-{end}'})
        with urllib.request.urlopen(request, timeout=60) as response:
            expected = f'bytes {start}-{end}/{self.size}'
            if response.status != 206 or response.headers.get('Content-Range') != expected:
                raise OSError('Figshare did not return the requested range; use --archive as a fallback')
            data = response.read(length + 1)
        if len(data) != length:
            raise OSError('Incomplete archive range')
        self.position += length
        self.requested_bytes += length
        return data


def extract_selected(archive=None):
    """Extract the pinned pair from a local archive or from Figshare."""
    with (ROOT / 'data/van_der_zee_provenance.json').open(encoding='utf-8') as file:
        selection = json.load(file)['report_selection']
    members = [selection['walking_member'], selection['static_member']]
    source = archive if archive is not None else RemoteArchive(selection['archive_file'], selection['archive_size_bytes'])
    with zipfile.ZipFile(source) as zipped:
        # ZipFile verifies each member's CRC before anything is written.
        pair = [zipped.read(member) for member in members]
    for data, key in zip(pair, ('walking_sha256', 'static_sha256')):
        if hashlib.sha256(data).hexdigest() != selection[key]:
            raise ValueError(f'Selected C3D fails the pinned {key} check')
    for member, data in zip(members, pair):
        name = Path(member).name
        temporary = RAW / (name + '.partial')
        temporary.write_bytes(data)
        temporary.replace(RAW / name)
        print(RAW / name)
    if isinstance(source, RemoteArchive):
        print(f'Fetched {source.requested_bytes:,} bytes of the published ZIP.')


def main():
    p=argparse.ArgumentParser(); p.add_argument('--download',action='store_true'); p.add_argument('--archive',type=Path); p.add_argument('--trial'); p.add_argument('--static')
    p.add_argument('--selected', action='store_true', help='Extract the report pair, using byte ranges if no local archive is provided')
    a=p.parse_args(); archive=a.archive
    if a.selected:
        if a.download or a.trial or a.static:
            p.error('--selected takes only an optional --archive')
        extract_selected(archive)
        return
    if a.download:
        with urllib.request.urlopen(API,timeout=60) as r: meta=json.load(r)
        (RAW/'figshare_metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8'); files=meta['files']; print([(f['name'],f['size']) for f in files]); candidates=[f for f in files if f['name'].lower().endswith('.zip')]
        if len(candidates)!=1: raise SystemExit('Choose the archive manually: https://doi.org/10.6084/m9.figshare.19718500')
        f=candidates[0]; archive=RAW/Path(f['name']).name
        if not archive.exists() or archive.stat().st_size!=f['size']:
            print('Downloading',f['name'],f['size'],'bytes'); temp=archive.with_suffix('.partial')
            download_url=f.get('download_url') or f.get('downloadUrl')
            if not download_url: raise KeyError('Figshare file metadata has no download URL')
            with urllib.request.urlopen(download_url,timeout=120) as r,temp.open('wb') as dest: shutil.copyfileobj(r,dest)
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
