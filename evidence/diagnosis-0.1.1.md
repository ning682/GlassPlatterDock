# 0.1.1 focused correction

## Observed, not inferred

Read-only host_file inspection of `.jbroot-F3F5444B717E4640` found both `Library/PreferenceLoader/Preferences/GlassPlatterDock.plist` and `Library/PreferenceBundles/GlassPlatterDockPrefs.bundle` (executable, Info.plist, Root.plist, signature directory). Clock uses those same parent directories; **Preferences is the correct spelling**. The target is installed, not missing. Clock's installed entry includes `isController=true`; the 0.1.0 entry lacked it. It is added without adding an unapproved icon.

Host delivery/mount reported paths but those paths were not accessible to the Linux analysis tools; no claim of examining the installed binary itself is made. We instead inspected the actual archived 0.1.0 production deb, working Clock 1.0.10 arm64e deb, and CC18 successful production arm64e deb. Clock has no forced RootHide load; CC18 uses `@loader_path/.jbroot/usr/lib/libroothide.dylib` where needed. 0.1.0 forced `/usr/lib/libroothide.dylib` into **both** binaries from an unused link stub, a non-relocated load dependency which can block dyld before the preference principal class or SpringBoard constructor. RootHide upstream Makefile likewise uses `@loader_path/.jbroot/...`, not that absolute path. No RootHide symbols or custom filesystem paths are actually used here; 0.1.1 removes this dependency instead of inventing a `_jbroot` or `roothide_jbroot` bridge. The package retains its RootHide dependency and proper root-relative staging.

## Background rejection

1. 0.1.0 accepted only `native.layer.cornerRadius == height/2` (1.5pt tolerance), even when the system clips in an internal layer/mask. 0.1.1 requires actual full-size capsule clipping evidence on the layer, clipping sublayer, or mask (depth <=4); an exact rounded CGPath mask is supported. It never assigns a default radius on an unknown shape.
2. 0.1.0 required the converted background to fit Dock bounds +/-2pt. Reported `MTMaterialView` frame `(14.6667,-3.6667,383,62.6667)` necessarily fails the y limit **if the reported parent is the hooked Dock coordinate space**. New production C guard allows at most 8pt per edge. The regression executes this exact negative offset, finite-value and out-of-range cases. Actual converted coordinates remain a device-verification item.
3. A populated UIVisualEffectView contentView no longer automatically counts as foreground when it contains only system VisualEffect/Backdrop/Material decoration. Every descendant is still traversed for icons, separators, controls and labels; unknown contentView children still reject.

Native material remains attached, with reversible alpha ownership; glass is inserted below that background, is noninteractive, and preserves system content. Upstream Swift renderer and visual design are byte-identical. Enabled defaults true in both runtime and settings; it was not false. The existing generated Swift bridge, principal class and constructor are retained, and native CI must compile/link them, not only parse a shim. Runtime hooks use ObjC IMP replacement, not MSHookMessageEx; therefore there is no manual substrate dylib path to resolve. The substrate package dependency and SpringBoard-only filter are retained.

## Limits

These are source/package defects and conditional geometry evidence, not a claim of one proven device dyld failure. No dyld log, live hierarchy or 0.1.1 device execution was captured. A successful build and independent code-page/resource signature checks cannot establish actual PreferenceLoader visibility or Dock rendering. No install, injection, restart, apt publication or release is performed.
