# Runtime and delivery contract

## Scope and shape

Only SpringBoard is injected by the filter, with a second runtime bundle-ID guard. There are exactly two class names and two no-argument lifecycle selectors. Installation is once per process; each replacement captures its own IMP. `class_addMethod` localizes inherited selectors rather than modifying UIKit's superclass implementation. A per-instance reentrancy guard spans original invocation, subclass/superclass chaining, and overlay updates, with `@finally` cleanup.

Candidate discovery is limited to object-returning `backgroundView`, `_backgroundView`, `_backgroundMaterialView` selectors or object-typed ivars. A candidate must be a UIView/known material, a strict descendant of the hooked Dock, attached to the same window, geometrically contained in the Dock with a bounded 8 pt native-platter outset allowance, and contain no identified icon, separator, label/control or populated effect content view. No global `MTMaterialView` methods are hooked.

The unmodified upstream renderer is capsule-only. Width must be 80...1400 pt, height 20...180 pt, width > 1.5 * height, and actual capsule evidence must exist on the candidate layer, a full-size clipping child layer, or a full-size mask (maximum depth four). Nonfinite, singular, 3D, off-center-anchor, unknown-radius and noncapsule backgrounds remain native. Full-size internal rounded clipping layers and exact capsule CGPath masks are inspected; unknown masks and dimensions alone never qualify. This strict policy may leave some iOS Docks entirely unchanged, pending authorized device evidence. It does not claim arbitrary rounded-rectangle support.

The reported 383 x 62.666 pt background is tested with a 31.333 pt radius and a nonzero (15, 13) parent-space offset. Bounds, center, transform and sibling order are copied from the actual background, **not** from `dock.bounds` or by assigning a transformed frame. Ancestor clipping and transforms stay system-owned. CoreAnimation-only animations are not independently mirrored; visual transition parity needs device verification.

## Ownership and lifecycle

The native material is never detached, reparented, globally hidden, or stripped of its children. The glass view is noninteractive and is inserted immediately below the native background in the same parent. Icons, drag handling, separators and other siblings are never modified. The renderer uses UIVisualEffectView live blur and upstream rasterized decorative rim/shadow images, not screen capture, cached wallpaper or Metal refraction.

Only the candidate's alpha is masked. The state stores the last observed native alpha and an ownership bit. Before each outer original layout/window callback it returns its owned alpha, so native code sees its original state and can write new values including zero. After original returns it reads the latest value and remasks only if still eligible. Native zero after original causes the overlay to be removed, not an unconditional restore to one. A detectable external nonzero alpha is never clobbered during restore. Two hooked Dock ancestors cannot claim the same material simultaneously.

A native write of **exactly zero outside an observed Dock callback** is indistinguishable from our mask; this is a documented ownership-observation limit, not a global setter hook. Device testing is required for native alpha animations and other tweaks modifying the same material.

Policy for temporary window loss: restore native alpha and remove the glass view immediately after original `didMoveToWindow`, retaining only the state record. Reattachment recreates the overlay using current native geometry and alpha. Disable, unsupported geometry, background replacement or Reduce Transparency likewise restores owned changes. Darwin preference updates iterate already-tracked weak Dock instances on the main queue, without respring. Reduce Transparency changes use NSNotificationCenter on the main queue.

## Preferences and package

One Enable switch (default true), no appearance modes and no GlassSwitchDock preferences. PreferenceLoader's entry includes `isController=true` and points to `GPDRootListController` inside `GlassPlatterDockPrefs.bundle`. The controller owns its own specifier cache and implements CFPreferences read/write plus Darwin notification. There is no assumed private superclass ivar offset. No icon asset, placeholder or Icon package field is supplied; user preview/selection is still required before adding one.

Manual-only workflow, no push/PR/schedule triggers, no release/upload-to-repository/apt actions. `all` is the default build choice. Real CPU subtype checks reject arm64 relabelled as arm64e. Rootless packages stage under `var/jb`; RootHide arm64e packages stage root-relative with explicit roothide and mobilesubstrate dependencies. Swift and ObjC compile/link via xcrun; final Swift linkage uses the Swift driver rather than guessing compatibility archives. The Preference framework link-only stub describes an existing runtime framework and is not shipped. No RootHide symbol or custom file path is used, so no unused RootHide dylib is forced into either binary. Pure Python writes Debian ar + tar.gz containers, avoiding macOS ar. Package metadata, licenses, filter, controller binary, Info.plist and Root.plist are staged; no postinst restarts anything.

## What the evidence does not establish

The Linux clang SDK parse uses a declaration shim for the generated Swift header. It checks Objective-C syntax only, not Swift-generated selector availability. Host C tests execute the same geometry header used at runtime. Python lifecycle tests are explicit substitutes, not execution of UIKit or SpringBoard. Debian tests use text-only fixtures, not a built plugin. 0.1.0 passed native build/link/sign checks but failed the user device observation. Native 0.1.1 evidence is tracked separately. iOS loading, real Dock recognition, visual matching, drag/rotation/window animations and native performance still require device verification. No install, injection, respring, release or apt publication is performed by this correction.

## License and modification notice

New integration, preferences, tests and tooling: Copyright 2026 Ning, Apache-2.0. Upstream `GlassPlatterView.swift`, `LICENSE`, and `NOTICE` are copied byte-for-byte; their Git blobs and SHA256 are recorded in `Vendor/GlassPlatter/UPSTREAM.json`. Integration is implemented in new files rather than modifying the upstream renderer. The original ning682/GlassPlatter repository was only read. Existing prior-session download files remain outside this new project.
