#!/usr/bin/env python3
"""Optional Linux clang parsing against an installed Apple SDK. No object/link output.
The header shim validates ObjC use sites only; actual Swift-generated bridge is unverified.
"""
import argparse,json,pathlib,subprocess,tempfile
R=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--sdk',required=True);a=p.parse_args()
with tempfile.TemporaryDirectory() as t:
    h=pathlib.Path(t)/'GlassPlatterDock-Swift.h'
    h.write_text('#import <UIKit/UIKit.h>\n@interface GPDGlassPlatterView : UIView\n- (instancetype)initWithFrame:(CGRect)frame;\n@end\n')
    for arch in ['arm64','arm64e']:
        for src in ['src/DockHook.m','prefs/GPDRootListController.m']:
            cmd=['clang','-target',arch+'-apple-ios15.0','-isysroot',a.sdk,'-fsyntax-only','-fobjc-arc','-fblocks','-fmodules','-Werror','-I'+t,str(R/src)]
            subprocess.run(cmd,check=True)
print(json.dumps({'objc_sdk_parse_units':4,'swift_header':'declaration shim only','native_build':False,'native_link':False,'device_test':False},indent=2))
