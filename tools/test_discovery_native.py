#!/usr/bin/env python3
"""Execute shipping discovery/ancestor functions using Foundation view fixtures.
Not UIKit, not SpringBoard, and not proof of device material geometry acceptance.
"""
import pathlib,platform,subprocess,tempfile
R=pathlib.Path(__file__).resolve().parents[1]
if platform.system()!='Darwin':
 print('Discovery Foundation fixture requires macOS; manual CI executes it')
 raise SystemExit(0)
s=(R/'src/DockHook.m').read_text()
target=s[s.index('static UIView *GPDTargetDock('):s.index('static BOOL GPDGeometry(')]
discovery=s[s.index('static void GPDCollectBackgrounds('):s.index('static void GPDUpdate(')]
source=r'''#import <Foundation/Foundation.h>
@interface UIView : NSObject
@property(nonatomic,weak) UIView *superview;
@property(nonatomic,strong) NSMutableArray<UIView *> *subviews;
@property(nonatomic) BOOL eligible;
- (void)addSubview:(UIView *)view;
@end
@implementation UIView
- (instancetype)init { if ((self=[super init])) _subviews=[NSMutableArray array]; return self; }
- (void)addSubview:(UIView *)v { v.superview=self; [self.subviews addObject:v]; }
@end
@interface UIControl : UIView @end
@implementation UIControl @end
@interface UILabel : UIView @end
@implementation UILabel @end
@interface SBDockView : UIView @end
@implementation SBDockView @end
@interface SBFloatingDockPlatterView : UIView @end
@implementation SBFloatingDockPlatterView @end
@interface MTMaterialView : UIView @end
@implementation MTMaterialView @end
@interface SBIconView : UIView @end
@implementation SBIconView @end
@interface GPDGlassPlatterView : UIView @end
@implementation GPDGlassPlatterView @end
static void GPDDiagnose(UIView *dock, NSString *message) {}
static BOOL GPDGeometry(UIView *dock, UIView *view) { return view.eligible; }
''' + target + discovery + r'''
#define CHECK(c) do { NSCAssert((c),@"discovery assertion"); count++; } while(0)
static MTMaterialView *material(void) { MTMaterialView *v=[MTMaterialView new];v.eligible=YES;return v; }
int main(void) { @autoreleasepool {
 unsigned count=0;
 UIView *outer=[SBDockView new],*dock=[SBFloatingDockPlatterView new];[outer addSubview:dock];
 UIView *wrap=[UIView new];MTMaterialView *native=material();[dock addSubview:wrap];[wrap addSubview:native];
 CHECK(GPDFindBackground(dock)==native); // No background selector or ivar exists.
 CHECK(GPDTargetDock(native)==dock);CHECK(GPDTargetDock(dock)==dock);
 CHECK(GPDTargetDock([UIView new])==nil);
 CHECK(GPDTargetDock(outer)==outer);
 MTMaterialView *inner=material();[native addSubview:inner];
 CHECK(GPDFindBackground(dock)==native); // Nested internal material isn't a second backdrop.
 MTMaterialView *second=material();[dock addSubview:second];CHECK(GPDFindBackground(dock)==nil);
 [dock.subviews removeObject:second];
 UIView *owned=[GPDGlassPlatterView new];[owned addSubview:material()];[dock addSubview:owned];
 CHECK(GPDFindBackground(dock)==native);
 CHECK(GPDFindBackground(dock)==native); // Repeated layouts retain the same background.
 UIView *icon=[SBIconView new];[icon addSubview:material()];[dock addSubview:icon];CHECK(GPDFindBackground(dock)==native);
 UIView *control=[UIControl new];[control addSubview:material()];[dock addSubview:control];CHECK(GPDFindBackground(dock)==native);
 UIView *label=[UILabel new];[label addSubview:material()];[dock addSubview:label];CHECK(GPDFindBackground(dock)==native);
 UIView *empty=[SBFloatingDockPlatterView new];CHECK(GPDFindBackground(empty)==nil);
 UIView *large=[SBFloatingDockPlatterView new];[large addSubview:material()];
 for (unsigned i=0;i<65;i++) [large addSubview:[UIView new]];
 CHECK(GPDFindBackground(large)==nil); // Partial traversal cannot qualify.
 UIView *deep=[SBFloatingDockPlatterView new],*cursor=deep;
 for (unsigned i=0;i<5;i++) { UIView *v=[UIView new];[cursor addSubview:v];cursor=v; }
 [cursor addSubview:material()];CHECK(GPDFindBackground(deep)==nil);
 NSLog(@"PASS %u production discovery/ancestor assertions; geometry is fixture-only",count);
} return 0; }
'''
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d);(p/'test.m').write_text(source)
 subprocess.run(['clang','-fobjc-arc','-fblocks',str(p/'test.m'),'-framework','Foundation','-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
