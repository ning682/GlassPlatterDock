#import <Foundation/Foundation.h>

// Shared by the shipping controller and macOS Foundation regression harness.
static NSArray<NSDictionary *> *GPDPreferenceRows(NSURL *url) {
    NSData *data = url ? [NSData dataWithContentsOfURL:url] : nil;
    if (!data) return nil;
    id root = [NSPropertyListSerialization propertyListWithData:data options:NSPropertyListImmutable format:NULL error:NULL];
    if (![root isKindOfClass:NSDictionary.class]) return nil;
    id rows = root[@"items"];
    if (![rows isKindOfClass:NSArray.class] || [rows count] != 2) return nil;
    if (![rows[0] isKindOfClass:NSDictionary.class] || ![rows[1] isKindOfClass:NSDictionary.class]) return nil;
    if (![rows[0][@"cell"] isEqual:@"PSGroupCell"] || ![rows[1][@"cell"] isEqual:@"PSSwitchCell"] ||
        ![rows[1][@"key"] isEqual:@"Enabled"]) return nil;
    return rows;
}
static NSArray<NSDictionary *> *GPDDefaultPreferenceRows(void) {
    return @[@{@"cell":@"PSGroupCell", @"label":@"GlassPlatterDock",
              @"footerText":@"系统实时模糊与原版亮暗边、阴影。仅适配可确认的胶囊 Dock 背景；未知布局保留系统效果。"},
             @{@"cell":@"PSSwitchCell", @"label":@"启用", @"key":@"Enabled", @"default":@YES,
               @"defaults":@"com.ning.glassplatterdock", @"get":@"readPreferenceValue:",
               @"set":@"setPreferenceValue:specifier:", @"PostNotification":@"com.ning.glassplatterdock.preferences.changed"}];
}
