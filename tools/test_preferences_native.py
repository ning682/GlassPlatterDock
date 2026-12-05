#!/usr/bin/env python3
"""Run actual shipping ObjC controller against a Foundation-only Preferences fixture.
Not UIKit/Preferences runtime validation. The fixture's table reads inherited cache.
"""
import pathlib,subprocess,tempfile,platform
R=pathlib.Path(__file__).resolve().parents[1]
if platform.system()!='Darwin':
 print('Foundation controller harness requires macOS; executed in manual CI')
 raise SystemExit(0)
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d);(p/'UIKit').mkdir()
 (p/'UIKit/UIKit.h').write_text('#import <Foundation/Foundation.h>\n@interface UIViewController : NSObject { @public NSArray *_specifiers; }\n@end\n')
 source='''#import "prefs/GPDRootListController.m"
@implementation UIViewController
@end
@implementation PSSpecifier
+ (instancetype)preferenceSpecifierNamed:(NSString *)n target:(id)t set:(SEL)s get:(SEL)g detail:(Class)d cell:(NSInteger)c edit:(Class)e { NSCAssert(c==0 || c==6,@"cell enum"); return [self new]; }
- (id)propertyForKey:(NSString *)k { return nil; }
- (void)setProperty:(id)v forKey:(NSString *)k {}
@end
@implementation PSListController
- (NSArray *)loadSpecifiersFromPlistName:(NSString *)n target:(id)t { return nil; }
@end
int main(int argc, const char **argv) { @autoreleasepool {
 NSURL *url=[NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[1]]];
 NSArray *rows=GPDPreferenceRows(url); NSCAssert(rows.count==2,@"real Root must parse, items is valid");
 NSCAssert([rows isEqual:GPDDefaultPreferenceRows()],@"fallback matches shipping rows exactly");
 NSCAssert(!GPDPreferenceRows(nil),@"missing resource");
 NSURL *bad=[NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[2]]];
 NSCAssert(!GPDPreferenceRows(bad),@"invalid root rejected");
 GPDRootListController *controller=[GPDRootListController new];
 NSArray *loaded=[controller specifiers]; NSCAssert(loaded.count==2,@"fallback must populate");
 NSCAssert(controller->_specifiers==loaded,@"table superclass cache must be populated; old shadow ivar fails");
 NSCAssert([controller specifiers]==loaded,@"cache must be reused");
 NSLog(@"PASS production parser, fallback, inherited table cache and cache reuse (not UIKit)");
} return 0; }
'''
 (p/'test.m').write_text(source);(p/'bad.plist').write_text('<plist version="1.0"><dict><key>items</key><array><string>bad</string></array></dict></plist>')
 subprocess.run(['clang','-fobjc-arc','-fblocks','-I'+d,'-I'+str(R),str(p/'test.m'),'-framework','Foundation','-framework','CoreFoundation','-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test'),str(R/'prefs/Root.plist'),str(p/'bad.plist')],check=True)
