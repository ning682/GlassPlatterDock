"""Package-format fixtures only; no plugin binary is built."""
import gzip,hashlib,importlib.util,io,pathlib,tarfile,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('mkdeb',R/'tools/mkdeb.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def members(data):
    assert data[:8]==b'!<arch>\n';p=8;result={}
    while p<len(data):
        h=data[p:p+60];assert h[58:]==b'`\n';n=h[:16].decode().strip().rstrip('/');length=int(h[48:58]);p+=60
        result[n]=data[p:p+length];p+=length+(length%2)
    assert p==len(data);return result
class Packaging(unittest.TestCase):
    def test_both_prefixes_and_reproducibility(self):
        for prefix,arch in [('var/jb/','arm64'),('','arm64e')]:
            with self.subTest(arch=arch),tempfile.TemporaryDirectory() as d:
                root=pathlib.Path(d);stage=root/'stage';(stage/'DEBIAN').mkdir(parents=True)
                (stage/'DEBIAN/control').write_text('Package: fixture\nArchitecture: iphoneos-'+arch+'\n')
                file=stage/(prefix+'Library/fixture.txt');file.parent.mkdir(parents=True);file.write_text('format fixture, not a Mach-O')
                out=root/'fixture.deb';a=m.build(stage,out);data=out.read_bytes();self.assertEqual(m.build(stage,out),a)
                ar=members(data);self.assertEqual(ar['debian-binary'],b'2.0\n')
                with tarfile.open(fileobj=io.BytesIO(gzip.decompress(ar['data.tar.gz']))) as tar:
                    item=tar.getmember('./'+prefix+'Library/fixture.txt');self.assertEqual(item.uid,0)
                    self.assertEqual(tar.extractfile(item).read(),file.read_bytes())
                with tarfile.open(fileobj=io.BytesIO(gzip.decompress(ar['control.tar.gz']))) as tar:
                    text=tar.extractfile('./md5sums').read().decode();self.assertIn(hashlib.md5(file.read_bytes()).hexdigest(),text)
if __name__=='__main__':unittest.main()
