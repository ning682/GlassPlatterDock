#!/usr/bin/env python3
"""Deterministic Debian 2.0 writer; no host ar dependency. Copyright Ning, Apache-2.0."""
import gzip,io,tarfile,hashlib
from pathlib import Path

def tar(root, paths):
    raw=io.BytesIO()
    with tarfile.open(fileobj=raw,mode='w',format=tarfile.USTAR_FORMAT) as t:
        for path in sorted(paths):
            if path.is_symlink(): raise ValueError('Symlinks are not accepted')
            i=t.gettarinfo(str(path),'./'+path.relative_to(root).as_posix())
            i.uid=i.gid=i.mtime=0; i.uname=i.gname='root'
            i.mode=0o755 if path.is_dir() or path.stat().st_mode&0o111 else 0o644
            if path.is_file():
                with path.open('rb') as f:t.addfile(i,f)
            elif path.is_dir():t.addfile(i)
            else:raise ValueError('Unsupported file type')
    return gzip.compress(raw.getvalue(),mtime=0)

def build(stage, output):
    stage=Path(stage);control=stage/'DEBIAN'
    assert (control/'control').is_file()
    paths=[x for x in stage.rglob('*') if x!=control and control not in x.parents]
    assert any(x.is_file() for x in paths)
    (control/'md5sums').write_text(''.join(hashlib.md5(x.read_bytes()).hexdigest()+'  '+x.relative_to(stage).as_posix()+'\n' for x in sorted(paths) if x.is_file()))
    data=b'!<arch>\n'
    for name,blob in [('debian-binary',b'2.0\n'),('control.tar.gz',tar(control,control.iterdir())),('data.tar.gz',tar(stage,paths))]:
        h=f'{name+"/":<16}{0:<12}{0:<6}{0:<6}{"100644":<8}{len(blob):<10}`\n'.encode()
        assert len(h)==60
        data+=h+blob+(b'\n' if len(blob)%2 else b'')
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True);output.write_bytes(data)
    return hashlib.sha256(data).hexdigest()
