# GlassPlatterDock

Standalone SpringBoard Dock appearance tweak for iOS. It adds the upstream GlassPlatter live-material view to the existing `SBFloatingDockPlatterView` without screenshots, Metal refraction, icon replacement, or GlassSwitchDock code.

- Package: `com.ning.glassplatterdock` / version `0.1.3` / author Ning
- Supported shape: the stock floating Dock capsule only; all unknown geometry fails open.
- Hook scope: `SBDockView`, `SBFloatingDockPlatterView`, and `MTMaterialView` layout/window callbacks. Material callbacks do nothing unless a supported Dock ancestor exists within eight levels. Discovery walks at most four descendant levels and 64 nodes, requires a unique eligible background, and seeds already-visible Docks once at startup.
- Build is intentionally manual-only on macOS/Xcode; this Linux checkout performs source and geometry checks only.

## Build (manual, not run here)

`./tools/build.sh` defaults to both variants; `./tools/build.sh arm64` or `./tools/build.sh arm64e` selects one. Use macOS with full Xcode (including the iPhoneOS SDK) and Python 3. Minimal private-framework link interfaces are checked in; Theos is not required. The script uses `xcrun`, Swift/clang and `tools/mkdeb.py`; it never invokes macOS `ar`, CI, injection, installation, or reboot. The package uses `/var/jb` for arm64 rootless and root-relative paths for real arm64e RootHide, with no unused RootHide dynamic-library dependency (matching the working Clock package); the RootHide package dependency is retained. Both binaries and the assembled PreferenceBundle are ad-hoc signed and verified. 0.1.0 previously passed the native manual build; 0.1.3 requires its own native build.

PreferenceLoader loads `prefs/Root.plist` and the ObjC controller. The Darwin notification `com.ning.glassplatterdock.preferences.changed` updates already-bound Dock instances; disabled state restores only this plugin's own material/overlay mutations.

## Attribution

`Vendor/GlassPlatter/GlassPlatterView.swift` is retained byte-for-byte from ning682/GlassPlatter at the recorded tree in `Vendor/GlassPlatter/UPSTREAM.json`, with upstream `LICENSE` and `NOTICE` retained.

No icon is included until selected by the user.

## Verification status

`python3 tools/check.py` and `python3 -m unittest discover -s tests -p '*_test.py' -v` run portable contracts, the actual C geometry guards, lifecycle substitutes and Debian-format fixtures. `tools/check_objc_syntax.py --sdk <installed SDK>` optionally parses both ObjC units for arm64/arm64e using Linux clang and an explicitly labelled bridge declaration shim. It does not generate or verify the actual Swift bridge.

See `CONTRACT.md` for geometry/lifecycle limits and `evidence/portable-checks.txt` for recorded output. The previous 0.1.0 native run succeeded, but device loading/effect failed. See `evidence/diagnosis-0.1.3.md` for the focused correction; the new native run is tracked outside the source tree. Real-device loading and visual behavior of 0.1.3 remain unverified.
