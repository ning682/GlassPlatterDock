#!/usr/bin/env python3
"""Portable source/metadata contract checks, not a native compiler."""
import ast,hashlib,json,pathlib,plistlib,re,subprocess
R=pathlib.Path(__file__).resolve().parents[1]
def main():
    n=0
    def check(v,msg):
        nonlocal n
        if not v:raise AssertionError(msg)
        n+=1
    for p in R.rglob('*.py'):
        if 'build' not in p.relative_to(R).parts:ast.parse(p.read_text(),filename=str(p));n+=1
    manifest=json.loads((R/'Vendor/GlassPlatter/UPSTREAM.json').read_text())
    original=next(x for x in manifest['files'] if x['path'].endswith('GlassPlatterView.swift'))
    b=(R/'Vendor/GlassPlatter/GlassPlatterView.swift').read_bytes()
    check(hashlib.sha256(b).hexdigest()==original['sha256'],'Vendor SHA256')
    check(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==original['sha'],'Vendor Git blob')
    for name in ['LICENSE','NOTICE']:
        record=next(x for x in manifest['files'] if x['path']==name)
        check(hashlib.sha256((R/name).read_bytes()).hexdigest()==record['sha256'],'Retain upstream '+name)
    for p in R.rglob('*.plist'):plistlib.loads(p.read_bytes());n+=1
    root=plistlib.loads((R/'prefs/Root.plist').read_bytes())
    switches=[x for x in root['items'] if x['cell']=='PSSwitchCell']
    check(len(switches)==1 and switches[0]['key']=='Enabled','one working switch')
    control=(R/'control').read_text()
    for s in ['Package: com.ning.glassplatterdock','Version: 0.1.3','Author: Ning']:check(s in control,s)
    workflow=(R/'.github/workflows/manual-build.yml').read_text()
    check('workflow_dispatch:' in workflow,'manual dispatch')
    check(not re.search(r'^\s+(push|pull_request|schedule|workflow_run):',workflow,re.M),'no automatic workflow')
    hook=(R/'src/DockHook.m').read_text()
    for s in ['class_addMethod','method_setImplementation','imp_implementationWithBlock','@finally','GPDGeometry','native.bounds','native.center','native.transform','insertSubview:glass belowSubview:native','savedAlpha','GPDOwnerKey','didMoveToWindow','UIAccessibilityIsReduceTransparencyEnabled']:
        check(s in hook,'hook contract '+s)
    check('removeFromSuperview' not in hook.split('@implementation GPDState')[1].split('@end')[1],'never detach native material')
    sources='\n'.join(p.read_text() for base in ['src','Vendor'] for p in (R/base).rglob('*') if p.suffix in ['.m','.h','.swift'])
    for forbidden in ['drawViewHierarchy','renderInContext','snapshotView','MTLCreateSystemDefaultDevice','GlassSwitchDock','TODO','FIXME']:check(forbidden not in sources,'no '+forbidden)
    check('@objc(GPDGlassPlatterView)' in sources,'Swift ObjC runtime name')
    check('GlassPlatterDock-Swift.h' in hook,'generated Swift header used')
    for text in ['GPDTargetDock', 'GPDCollectBackgrounds', 'visited > 64', 'found.count != 1', 'GPDShapeAllowed(capsule, knownFloating)', 'GPDDiscoverVisibleDocks', '@"MTMaterialView"']:
        check(text in hook, 'discovery contract '+text)
    check('test_discovery_native.py' in workflow, 'production discovery fixture runs in manual CI')

    check(not list(R.rglob('*.png')),'no unapproved icon')
    subprocess.run(['sh','-n',str(R/'tools/build.sh')],check=True);n+=1
    print(json.dumps({'portable_contract_checks':n,'vendor_byte_identical':True,'native_build':False,'device_test':False},indent=2))
if __name__=='__main__':main()
