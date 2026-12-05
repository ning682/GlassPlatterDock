#import <UIKit/UIKit.h>
#import <CoreFoundation/CoreFoundation.h>
#import "GPDPreferenceRows.h"

// Minimal declarations for the private Preferences framework used by PreferenceLoader.
@interface PSSpecifier : NSObject
- (id)propertyForKey:(NSString *)key;
+ (instancetype)preferenceSpecifierNamed:(NSString *)name target:(id)target set:(SEL)set get:(SEL)get detail:(Class)detail cell:(NSInteger)cell edit:(Class)edit;
- (void)setProperty:(id)value forKey:(NSString *)key;
@end
@interface PSListController : UIViewController
- (NSArray *)loadSpecifiersFromPlistName:(NSString *)name target:(id)target;
@end
@interface GPDRootListController : PSListController
@end
@implementation GPDRootListController
- (NSArray *)specifiers {
    // Use PSListController's actual cache, as in the working Clock controller.
    // A second subclass ivar hides the parent's cache used by the table machinery.
    NSArray *items = [self valueForKey:@"_specifiers"];
    if (!items) {
        NSBundle *bundle = [NSBundle bundleForClass:GPDRootListController.class];
        NSURL *url = [bundle URLForResource:@"Root" withExtension:@"plist"];
        NSArray *rows = GPDPreferenceRows(url);
        items = [self loadSpecifiersFromPlistName:@"Root" target:self];
        BOOL fallback = items.count != 2;
        if (fallback) {
            NSMutableArray *built = [NSMutableArray array];
            for (NSDictionary *row in rows ?: GPDDefaultPreferenceRows()) {
                BOOL group = [row[@"cell"] isEqual:@"PSGroupCell"];
                PSSpecifier *specifier = [PSSpecifier preferenceSpecifierNamed:row[@"label"] target:self
                    set:group ? NULL : @selector(setPreferenceValue:specifier:)
                    get:group ? NULL : @selector(readPreferenceValue:)
                    detail:Nil cell:group ? 0 : 6 edit:Nil];
                for (NSString *key in row) [specifier setProperty:row[key] forKey:key];
                [built addObject:specifier];
            }
            items = built;
        }
        [self setValue:items forKey:@"_specifiers"];
        NSLog(@"[GlassPlatterDock] prefs class=%@ Root=%@ rows=%lu loaded=%lu fallback=%d", NSStringFromClass(self.class), url.path, (unsigned long)rows.count, (unsigned long)items.count, fallback);
    }
    return items;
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
