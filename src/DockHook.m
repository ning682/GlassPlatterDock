#import <UIKit/UIKit.h>
#import <objc/runtime.h>
#import <objc/message.h>
#import <CoreFoundation/CoreFoundation.h>
#import "GlassPlatterDock-Swift.h"
#include "GPDGeometry.h"

static NSString *const GPDDomain = @"com.ning.glassplatterdock";
static const void *GPDStateKey = &GPDStateKey, *GPDBusyKey = &GPDBusyKey;
static const void *GPDOwnerKey = &GPDOwnerKey;
static BOOL GPDEnabled = YES;
static NSHashTable<UIView *> *GPDDocks;
static const void *GPDDiagnosticKey = &GPDDiagnosticKey;
static void GPDDiagnose(UIView *dock, NSString *message) {
    NSMutableSet *seen = objc_getAssociatedObject(dock, GPDDiagnosticKey);
    if (!seen) { seen = [NSMutableSet set]; objc_setAssociatedObject(dock, GPDDiagnosticKey, seen, OBJC_ASSOCIATION_RETAIN_NONATOMIC); }
    if (seen.count >= 12 || [seen containsObject:message]) return;
    [seen addObject:message];
    NSLog(@"[GlassPlatterDock] dock=%@ %@", NSStringFromClass(dock.class), message);
}

@interface GPDState : NSObject
@property(nonatomic, weak) UIView *dock;
@property(nonatomic, weak) UIView *native;
@property(nonatomic, strong) UIView *glass;
@property(nonatomic) CGFloat savedAlpha;
@property(nonatomic) BOOL ownsAlpha;
- (void)prepareNativeLayout;
- (void)restore;
@end
@implementation GPDState
- (void)prepareNativeLayout {
    // Let each original layout/window callback see its own material alpha, not our mask.
    if (self.ownsAlpha && self.native.alpha == 0) self.native.alpha = self.savedAlpha;
    self.ownsAlpha = NO;
}
- (void)restore {
    UIView *native = self.native;
    // Never undo a distinguishable external write; zero is the value we own.
    if (self.ownsAlpha && native && native.alpha == 0) native.alpha = self.savedAlpha;
    if (objc_getAssociatedObject(native, GPDOwnerKey) == self)
        objc_setAssociatedObject(native, GPDOwnerKey, nil, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    self.ownsAlpha = NO;
    [self.glass removeFromSuperview]; self.glass = nil; self.native = nil;
}
@end

static id GPDGetObject(UIView *dock, NSString *name) {
    SEL sel = NSSelectorFromString(name);
    if ([dock respondsToSelector:sel]) {
        NSMethodSignature *sig = [dock methodSignatureForSelector:sel];
        if (sig.numberOfArguments == 2 && sig.methodReturnType[0] == '@') {
            return ((id(*)(id,SEL))objc_msgSend)(dock, sel);
        }
    }
    Ivar ivar = class_getInstanceVariable(object_getClass(dock), name.UTF8String);
    if (ivar && ivar_getTypeEncoding(ivar)[0] == '@') return object_getIvar(dock, ivar);
    return nil;
}

static BOOL GPDMaterialDecoration(UIView *view) {
    NSString *name = NSStringFromClass(view.class);
    return [name containsString:@"VisualEffect"] || [name containsString:@"Backdrop"] ||
        [name containsString:@"Material"];
}

static BOOL GPDContainsForeground(UIView *view) {
    // Never hide a material that is also hosting Dock content.
    if ([view isKindOfClass:UIControl.class] || [view isKindOfClass:UILabel.class]) return YES;
    NSString *name = NSStringFromClass(view.class);
    if ([name rangeOfString:@"Icon" options:NSCaseInsensitiveSearch].location != NSNotFound ||
        [name rangeOfString:@"Separator" options:NSCaseInsensitiveSearch].location != NSNotFound) return YES;
    if ([view isKindOfClass:UIVisualEffectView.class]) {
        for (UIView *child in ((UIVisualEffectView *)view).contentView.subviews)
            if (!GPDMaterialDecoration(child) || GPDContainsForeground(child)) return YES;
    }
    for (UIView *child in view.subviews) if (GPDContainsForeground(child)) return YES;
    return NO;
}

// Require actual capsule clipping evidence, never infer a radius from aspect ratio.
static BOOL GPDCapsuleLayer(CALayer *layer, CALayer *root, CGRect bounds, NSUInteger depth, BOOL mask) {
    if (!layer || depth > 4) return NO;
    CGRect covered = [layer convertRect:layer.bounds toLayer:root];
    if (!GPDLayerCovers(covered.origin.x, covered.origin.y, covered.size.width, covered.size.height,
                        bounds.origin.x, bounds.origin.y, bounds.size.width, bounds.size.height)) return NO;
    if (GPDLayerCapsuleEvidence(covered.origin.x, covered.origin.y, covered.size.width, covered.size.height,
        bounds.origin.x, bounds.origin.y, bounds.size.width, bounds.size.height,
        layer.cornerRadius, mask || layer == root || layer.masksToBounds)) return YES;
    if (mask && [layer isKindOfClass:CAShapeLayer.class]) {
        CGPathRef path = ((CAShapeLayer *)layer).path;
        CGPathRef capsule = CGPathCreateWithRoundedRect(layer.bounds, layer.bounds.size.height/2, layer.bounds.size.height/2, NULL);
        BOOL matches = path && CGPathEqualToPath(path, capsule);
        CGPathRelease(capsule);
        if (matches) return YES;
    }
    if (GPDCapsuleLayer(layer.mask, root, bounds, depth+1, YES)) return YES;
    for (CALayer *child in layer.sublayers)
        if (GPDCapsuleLayer(child, root, bounds, depth+1, NO)) return YES;
    return NO;
}

static BOOL GPDGeometry(UIView *dock, UIView *native) {
    if (!native || native == dock || !native.superview || ![native isDescendantOfView:dock]) return NO;
    if (!dock.window || native.window != dock.window || native.hidden) return NO;
    // Accept only a known material background, never a container holding icons/separators.
    Class material = NSClassFromString(@"MTMaterialView");
    if (![native isKindOfClass:UIVisualEffectView.class] && !(material && [native isKindOfClass:material])) return NO;
    if (GPDContainsForeground(native)) return NO;
    CGRect b = native.bounds;
    // Upstream raster math is capsule-specific. Unknown/rounded rectangles stay native.
    if (!GPDValidCapsule(b.origin.x, b.origin.y, b.size.width, b.size.height, b.size.height/2) ||
        !GPDCapsuleLayer(native.layer, native.layer, b, 0, NO)) return NO;
    CGAffineTransform t = native.transform;
    if (!CATransform3DIsAffine(native.layer.transform) || !GPDValidTransform(t.a, t.b, t.c, t.d, t.tx, t.ty)) return NO;
    if (!isfinite(native.center.x) || !isfinite(native.center.y)) return NO;
    CGRect inDock = [native convertRect:b toView:dock];
    CGRect d = dock.bounds;
    if (CGRectIsNull(inDock) || CGRectIsEmpty(inDock) ||
        !GPDValidOutset(d.origin.x, d.origin.y, d.size.width, d.size.height,
                       inDock.origin.x, inDock.origin.y, inDock.size.width, inDock.size.height)) return NO;
    // Normal UIKit anchors are required for exact bounds/center/transform copying.
    CGPoint anchor = native.layer.anchorPoint;
    return fabs(anchor.x - 0.5) < 0.0001 && fabs(anchor.y - 0.5) < 0.0001;
}

static UIView *GPDFindBackground(UIView *dock) {
    for (NSString *name in @[@"backgroundView", @"_backgroundView", @"_backgroundMaterialView"]) {
        id value = GPDGetObject(dock, name);
        if ([value isKindOfClass:UIView.class]) {
            BOOL accepted = GPDGeometry(dock, value);
            GPDDiagnose(dock, [NSString stringWithFormat:@"candidate=%@ class=%@ geometry=%@ (material/foreground/capsule/window/transform/outset/anchor gates)", name, NSStringFromClass([value class]), accepted ? @"accepted" : @"rejected"]);
            if (accepted) return value;
        }
    }
    return nil;
}

static void GPDUpdate(UIView *dock) {
    GPDState *state = objc_getAssociatedObject(dock, GPDStateKey);
    if (!GPDEnabled || !dock.window || UIAccessibilityIsReduceTransparencyEnabled()) { [state restore]; return; }
    UIView *native = GPDFindBackground(dock);
    if (!native) { GPDDiagnose(dock, @"no validated background; retaining native effect"); [state restore]; return; }
    GPDState *owner = objc_getAssociatedObject(native, GPDOwnerKey);
    if (owner && owner != state) { [state restore]; return; }
    if (!state) {
        state = [GPDState new]; state.dock = dock;
        objc_setAssociatedObject(dock, GPDStateKey, state, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    }
    if (state.native != native) [state restore];
    if (!state.glass) {
        state.native = native;
        state.glass = [[GPDGlassPlatterView alloc] initWithFrame:CGRectZero];
        state.glass.userInteractionEnabled = NO;
        state.savedAlpha = native.alpha;
        // If another component already made the native background invisible, do not claim it.
        if (state.savedAlpha <= 0) { [state restore]; return; }
        state.ownsAlpha = YES;
        objc_setAssociatedObject(native, GPDOwnerKey, state, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    } else if (!state.ownsAlpha || native.alpha != 0) {
        // Include a native zero written during the original callback: it means stay hidden.
        state.savedAlpha = native.alpha;
        if (state.savedAlpha <= 0) { [state restore]; return; }
        state.ownsAlpha = YES;
    }
    UIView *glass = state.glass;
    // Keep the native material attached so its own layout/animation lifecycle continues.
    // Insert at exactly its sibling slot, never over icon/separator siblings.
    [native.superview insertSubview:glass belowSubview:native];
    [CATransaction begin]; [CATransaction setDisableActions:YES];
    glass.transform = CGAffineTransformIdentity;
    glass.bounds = native.bounds;
    glass.center = native.center;
    glass.transform = native.transform;
    glass.layer.zPosition = native.layer.zPosition;
    glass.alpha = state.savedAlpha;
    native.alpha = 0;
    [glass setNeedsLayout]; [glass layoutIfNeeded];
    [CATransaction commit];
}

static void GPDReload(void) {
    CFPreferencesAppSynchronize((__bridge CFStringRef)GPDDomain);
    CFPropertyListRef value = CFPreferencesCopyAppValue(CFSTR("Enabled"), (__bridge CFStringRef)GPDDomain);
    GPDEnabled = !value || CFGetTypeID(value) != CFBooleanGetTypeID() || CFBooleanGetValue((CFBooleanRef)value);
    if (value) CFRelease(value);
    for (UIView *dock in GPDDocks.allObjects) {
        if ([objc_getAssociatedObject(dock, GPDBusyKey) boolValue]) continue;
        objc_setAssociatedObject(dock, GPDBusyKey, @YES, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        @try { GPDUpdate(dock); } @finally { objc_setAssociatedObject(dock, GPDBusyKey, nil, OBJC_ASSOCIATION_RETAIN_NONATOMIC); }
    }
}
static void GPDNotification(CFNotificationCenterRef c, void *o, CFStringRef n, const void *x, CFDictionaryRef i) {
    dispatch_async(dispatch_get_main_queue(), ^{ GPDReload(); });
}

static void GPDHook(Class cls, SEL selector) {
    if (!cls) return;
    Method method = class_getInstanceMethod(cls, selector);
    if (!method || method_getNumberOfArguments(method) != 2) return;
    char result[8]; method_getReturnType(method, result, sizeof(result));
    if (result[0] != 'v') return;
    IMP original = method_getImplementation(method);
    // Capture one original per class + selector; never one global IMP shared by subclasses.
    IMP replacement = imp_implementationWithBlock(^(UIView *view) {
        BOOL outer = ![objc_getAssociatedObject(view, GPDBusyKey) boolValue];
        if (outer) objc_setAssociatedObject(view, GPDBusyKey, @YES, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        @try {
            if (outer) [objc_getAssociatedObject(view, GPDStateKey) prepareNativeLayout];
            ((void(*)(id,SEL))original)(view, selector);
            if (outer) { [GPDDocks addObject:view]; GPDUpdate(view); }
        } @finally {
            if (outer) objc_setAssociatedObject(view, GPDBusyKey, nil, OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        }
    });
    // An inherited method must be added on this class, not replaced on its superclass.
    if (!class_addMethod(cls, selector, replacement, method_getTypeEncoding(method))) {
        method_setImplementation(class_getInstanceMethod(cls, selector), replacement);
    }
}

__attribute__((constructor)) static void GPDStart(void) {
    dispatch_async(dispatch_get_main_queue(), ^{
        static dispatch_once_t once;
        dispatch_once(&once, ^{
            if (![NSBundle.mainBundle.bundleIdentifier isEqualToString:@"com.apple.springboard"]) return;
            GPDDocks = [NSHashTable weakObjectsHashTable];
            GPDReload();
            CFNotificationCenterAddObserver(CFNotificationCenterGetDarwinNotifyCenter(), NULL, GPDNotification,
                CFSTR("com.ning.glassplatterdock.preferences.changed"), NULL, CFNotificationSuspensionBehaviorDeliverImmediately);
            [[NSNotificationCenter defaultCenter] addObserverForName:UIAccessibilityReduceTransparencyStatusDidChangeNotification
                object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification *note) { GPDReload(); }];
            for (NSString *name in @[@"SBDockView", @"SBFloatingDockPlatterView"]) {
                NSLog(@"[GlassPlatterDock] hook class=%@ available=%d", name, NSClassFromString(name) != Nil);
                GPDHook(NSClassFromString(name), @selector(layoutSubviews));
                GPDHook(NSClassFromString(name), @selector(didMoveToWindow));
            }
        });
    });
}
