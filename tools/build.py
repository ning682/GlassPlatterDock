#!/usr/bin/env python3
"""Manual Xcode-only build. Never installs, injects, dispatches CI, or publishes."""
import argparse,json,os,pathlib,platform,plistlib,shutil,struct,subprocess
import mkdeb
R=pathlib.Path(__file__).resolve().parents[1]
def run(*cmd):
    print('+', ' '.join(map(str,cmd)),flush=True)
    subprocess.run(list(map(str,cmd)),cwd=R,check=True)
def output(*cmd):return subprocess.check_output(cmd,text=True).strip()
def subtype(path, arch):
    data=path.read_bytes(); magic,cpu,sub=struct.unpack_from('<III',data)
    assert magic==0xfeedfacf and cpu==0x100000c,(path,'not thin ARM64 Mach-O')
    assert (sub&0xffffff)==(2 if arch=='arm64e' else 0),(path,'not requested real CPU subtype',sub)
    if arch=='arm64e': assert sub&0x80000000,(path,'missing arm64e ABI capability')
def build(arch):
    if platform.system()!='Darwin':raise SystemExit('macOS with full Xcode required; no Linux native build substitute')
    sdk=output('xcrun','--sdk','iphoneos','--show-sdk-path')
    target=f'{arch}-apple-ios15.0'; b=R/'build'/arch
    if b.exists():shutil.rmtree(b)
    b.mkdir(parents=True)
    run('python3','tools/check.py')
    common=['-target',target,'-isysroot',sdk,'-O2','-fobjc-arc','-fmodules','-fblocks', '-I'+str(b)]
    swift=['xcrun','--sdk','iphoneos','swiftc','-target',target,'-sdk',sdk,'-swift-version','5','-O','-module-name','GlassPlatterDock']
    run(*swift,'-parse-as-library','-whole-module-optimization','-emit-object','-emit-module','-emit-module-path',b/'GlassPlatterDock.swiftmodule','-emit-objc-header','-emit-objc-header-path',b/'GlassPlatterDock-Swift.h',R/'Vendor/GlassPlatter/GlassPlatterView.swift',R/'src/GlassPlatterDock.swift','-o',b/'Glass.o')
    run('xcrun','--sdk','iphoneos','clang',*common,'-c',R/'src/DockHook.m','-o',b/'DockHook.o')
    flags=['-Xlinker','-undefined','-Xlinker','error','-Xlinker','-rpath','-Xlinker','/usr/lib/swift']
    # No jbroot/dlopen/custom resource paths are used by either binary.
    # Match working Clock/CC18: do not force an unused /usr/lib/libroothide load.
    dylib=b/'GlassPlatterDock.dylib'
    run(*swift,'-emit-library',b/'Glass.o',b/'DockHook.o','-framework','UIKit','-framework','QuartzCore','-framework','Accelerate','-framework','CoreFoundation',*flags,'-Xlinker','-install_name','-Xlinker','@rpath/GlassPlatterDock.dylib','-o',dylib)
    pref=b/'GlassPlatterDockPrefs'
    run('xcrun','--sdk','iphoneos','clang',*common,'-bundle',R/'prefs/GPDRootListController.m','-framework','UIKit','-framework','Foundation','-framework','CoreFoundation','-F'+str(R/'packaging/stubs'),'-framework','Preferences',*flags,'-o',pref)
    for f in [dylib,pref]:
        subtype(f,arch)
        run('codesign','--force','--sign','-','--timestamp=none',f)
        run('codesign','--verify','--strict',f)
        deps=output('xcrun','otool','-L',str(f))
        (b/(f.name+'.dependencies.txt')).write_text(deps+'\n')
        assert 'libroothide.dylib' not in deps, 'unused RootHide dependency must not return'
    stage=b/'stage'; base=stage/('var/jb' if arch=='arm64' else '')
    lib=base/'Library/MobileSubstrate/DynamicLibraries'
    pb=base/'Library/PreferenceBundles/GlassPlatterDockPrefs.bundle'
    entry=base/'Library/PreferenceLoader/Preferences'
    docs=base/'usr/share/doc/com.ning.glassplatterdock'
    for x in [lib,pb,entry,docs,stage/'DEBIAN']:x.mkdir(parents=True,exist_ok=True)
    shutil.copy2(dylib,lib/dylib.name)
    shutil.copy2(R/'packaging/GlassPlatterDock.plist',lib/'GlassPlatterDock.plist')
    shutil.copy2(pref,pb/pref.name)
    for f in ['Info.plist','Root.plist']:shutil.copy2(R/'prefs'/f,pb/f)
    shutil.copy2(R/'packaging/PreferenceLoader.plist',entry/'GlassPlatterDock.plist')
    for f in ['LICENSE','NOTICE']:shutil.copy2(R/f,docs/f)
    shutil.copy2(R/'Vendor/GlassPlatter/UPSTREAM.json',docs/'UPSTREAM.json')
    control=(R/'control').read_text().replace('Architecture: iphoneos-arm64','Architecture: iphoneos-'+arch)
    control=control.replace('preferenceloader\n','preferenceloader, mobilesubstrate'+(', roothide (>= 0.0.1)' if arch=='arm64e' else '')+'\n')
    (stage/'DEBIAN/control').write_text(control)
    for f in [lib/dylib.name,pb/pref.name]:f.chmod(0o755)
    # Seal the complete bundle after resources have been staged.
    run('codesign','--force','--sign','-','--timestamp=none',pb)
    run('codesign','--verify','--strict',pb)
    dest=R/'dist'/f'com.ning.glassplatterdock_0.1.3_iphoneos-{arch}.deb'
    digest=mkdeb.build(stage,dest)
    (dest.with_suffix('.deb.sha256')).write_text(digest+'  '+dest.name+'\n')
    print(json.dumps({'file':str(dest),'sha256':digest,'arch':arch,'native_build':True,'device_test':False}))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--arch',choices=['arm64','arm64e','all'],default='all');a=p.parse_args()
    for arch in (['arm64','arm64e'] if a.arch=='all' else [a.arch]):build(arch)
