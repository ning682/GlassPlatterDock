#import <UIKit/UIKit.h>
#import <CoreFoundation/CoreFoundation.h>

// Minimal declarations for the private Preferences framework used by PreferenceLoader.
@interface PSSpecifier : NSObject
- (id)propertyForKey:(NSString *)key;
@end
@interface PSListController : UIViewController
- (NSArray *)loadSpecifiersFromPlistName:(NSString *)name target:(id)target;
@end
@interface GPDRootListController : PSListController {
    NSArray *_specifiers;
}
@end
@implementation GPDRootListController
- (NSArray *)specifiers {
    if (!_specifiers) _specifiers = [self loadSpecifiersFromPlistName:@"Root" target:self];
    return _specifiers;
}
- (id)readPreferenceValue:(PSSpecifier *)specifier {
    CFPropertyListRef value = CFPreferencesCopyAppValue(CFSTR("Enabled"), CFSTR("com.ning.glassplatterdock"));
    return value ? CFBridgingRelease(value) : @YES;
}
- (void)setPreferenceValue:(id)value specifier:(PSSpecifier *)specifier {
    CFPreferencesSetAppValue(CFSTR("Enabled"), (__bridge CFPropertyListRef)@([value boolValue]), CFSTR("com.ning.glassplatterdock"));
    CFPreferencesAppSynchronize(CFSTR("com.ning.glassplatterdock"));
    CFNotificationCenterPostNotification(CFNotificationCenterGetDarwinNotifyCenter(),
        CFSTR("com.ning.glassplatterdock.preferences.changed"), NULL, NULL, true);
}
@end
