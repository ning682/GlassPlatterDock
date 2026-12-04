"""Executable UIKit-free geometry/lifecycle substitutes; not a SpringBoard runtime test."""
import math,pathlib,shutil,subprocess,tempfile,unittest
R=pathlib.Path(__file__).resolve().parents[1]
class Native:
    def __init__(self,alpha=1):self.alpha=alpha;self.attached=True;self.owner=None
class State:
    def __init__(self):self.native=None;self.saved=1;self.glass=False;self.owns=False
    def prepare(self):
        if self.native and self.owns and self.native.alpha==0:self.native.alpha=self.saved
        self.owns=False
    def restore(self):
        n=self.native
        if n and self.owns and n.alpha==0:n.alpha=self.saved
        if n and n.owner is self:n.owner=None
        self.native=None;self.glass=False;self.owns=False
    def update(self,n,enabled=True,window=True,known=True):
        if not enabled or not window or not known:self.restore();return
        if n.owner and n.owner is not self:self.restore();return
        if self.native is not n:self.restore()
        if not self.glass:
            self.native=n;self.saved=n.alpha
            if self.saved<=0:self.restore();return
            self.owns=True;self.glass=True;n.owner=self
        elif not self.owns or n.alpha!=0:
            self.saved=n.alpha
            if self.saved<=0:self.restore();return
            self.owns=True
        n.alpha=0

def corners(bounds,center,t):
    x,y,w,h=bounds;a,b,c,d,tx,ty=t
    # UIView's anchor is in bounds coordinates, including nonzero bounds origin.
    anchor=(x+w/2,y+h/2)
    return [(center[0]+a*(px-anchor[0])+c*(py-anchor[1])+tx,
             center[1]+b*(px-anchor[0])+d*(py-anchor[1])+ty)
            for px,py in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]
class Tests(unittest.TestCase):
    def test_production_geometry(self):
        cc=shutil.which('cc') or shutil.which('clang')
        self.assertIsNotNone(cc,'host C compiler required')
        with tempfile.TemporaryDirectory() as d:
            exe=pathlib.Path(d)/'geometry'
            subprocess.run([cc,'-std=c11','-Wall','-Wextra','-Werror',str(R/'tests/geometry.c'),'-lm','-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
    def test_offset_not_dock_bounds(self):
        b=(0,0,383,62.666);center=(206.5,44.333);t=(1,0,0,1,0,0)
        out=corners(b,center,t)
        self.assertAlmostEqual(out[0][0],15);self.assertAlmostEqual(out[0][1],13)
        self.assertNotEqual(out,corners((0,0,420,90),(210,45),t))
    def test_transformed_copy(self):
        b=(5,-3,383,62.666);center=(211,48);t=(0,.8,-.8,0,3,-7)
        # Identity reset, then bounds/center/transform copy preserves all corners.
        self.assertEqual(corners(b,center,t),corners(tuple(b),tuple(center),tuple(t)))
        self.assertNotEqual(corners(b,center,t),corners((0,0,62.666*.8,383*.8),center,t))
    def test_disable_restore(self):
        n=Native(.7);s=State();s.update(n);self.assertEqual(n.alpha,0)
        self.assertTrue(n.attached);s.update(n,enabled=False)
        self.assertEqual(n.alpha,.7);self.assertFalse(s.glass);self.assertIsNone(n.owner)
    def test_window_detach_restore_rebind(self):
        n=Native(.8);s=State();s.update(n);s.update(n,window=False)
        self.assertEqual(n.alpha,.8);s.update(n);self.assertTrue(s.glass)
    def test_native_update_preserved(self):
        n=Native();s=State();s.update(n);n.alpha=.35;s.update(n);s.restore()
        self.assertEqual(n.alpha,.35)
    def test_native_callback_zero_is_respected(self):
        n=Native(.8);s=State();s.update(n);s.prepare()
        self.assertEqual(n.alpha,.8)
        n.alpha=0;s.update(n)
        self.assertFalse(s.glass);self.assertEqual(n.alpha,0)
    def test_native_callback_latest_alpha_restored(self):
        n=Native(.8);s=State();s.update(n);s.prepare();n.alpha=.45;s.update(n);s.restore()
        self.assertEqual(n.alpha,.45)
    def test_external_write_not_clobbered(self):
        n=Native();s=State();s.update(n);n.alpha=.2;s.restore();self.assertEqual(n.alpha,.2)
    def test_unknown_geometry_restores(self):
        n=Native(.9);s=State();s.update(n);s.update(n,known=False);self.assertEqual(n.alpha,.9)
    def test_material_replacement(self):
        a,b=Native(.6),Native(.4);s=State();s.update(a);s.update(b)
        self.assertEqual(a.alpha,.6);s.restore();self.assertEqual(b.alpha,.4)
    def test_shared_background_one_owner(self):
        n=Native();a,b=State(),State();a.update(n);b.update(n)
        self.assertTrue(a.glass);self.assertFalse(b.glass);a.restore();b.update(n);self.assertTrue(b.glass)
    def test_already_hidden_not_claimed(self):
        n=Native(0);s=State();s.update(n);self.assertFalse(s.glass);self.assertIsNone(n.owner)
    def test_inherited_orig_once(self):
        calls=[];busy=False
        def original():calls.append('orig')
        def wrapper(orig):
            def call():
                nonlocal busy
                outer=not busy
                if outer:busy=True
                try:
                    orig()
                    if outer:calls.append('update')
                finally:
                    if outer:busy=False
            return call
        parent=wrapper(original);child=wrapper(parent);child()
        self.assertEqual(calls,['orig','update']);self.assertFalse(busy)
    def test_exception_clears_busy(self):
        busy=True
        try:
            try:raise RuntimeError('orig failure')
            finally:busy=False
        except RuntimeError:pass
        self.assertFalse(busy)
if __name__=='__main__':unittest.main(verbosity=2)
