# Runtime and delivery contract

## Scope and shape

Only SpringBoard is injected by the filter, with a second runtime bundle-ID guard. Three classes (SBDockView, SBFloatingDockPlatterView, MTMaterialView) have layout/window callbacks installed once per process. Material callbacks immediately defer to the original when no supported Dock ancestor is found within eight levels. Each replacement captures its own IMP, localizes inherited methods with class_addMethod, and uses a Dock-keyed reentrancy guard with @finally cleanup.

Background discovery walks at most four levels and 64 nodes within the supported Dock. It excludes known foreground subtrees, stops below an eligible material root, and rejects multiple candidates or node-budget overflow. The candidate must be a foreground-free known material in the same window, inside the Dock with an 8pt allowance, using finite invertible affine geometry and a normal anchor point. Existing visible Docks are seeded once by a window traversal capped at 2048 processed views.

The unchanged upstream renderer is capsule-only. Width is 80...1400pt, height 20...180pt, width > 1.5*height. Generic SBDockView requires actual full-size capsule layer/mask evidence. The explicit SBFloatingDockPlatterView host allows a supported-host fallback when public layer properties do not expose private backdrop clipping. This does not prove arbitrary native shapes are capsules or add rounded-rectangle rendering. Device visual validation remains necessary.

The reported 383 x 62.666 pt background is tested with a 31.333 pt radius and a nonzero (15, 13) parent-space offset. Bounds, center, transform and sibling order are copied from the actual background, **not** from `dock.bounds` or by assigning a transformed frame. Ancestor clipping and transforms stay system-owned. CoreAnimation-only animations are not independently mirrored; visual transition parity needs device verification.

## Ownership and lifecycle

The native material is never detached, reparented, globally hidden, or stripped of its children. The glass view is noninteractive and is inserted immediately below the native background in the same parent. Icons, drag handling, separators and other siblings are never modified. The renderer uses UIVisualEffectView live blur and upstream rasterized decorative rim/shadow images, not screen capture, cached wallpaper or Metal refraction.

Only the candidate's alpha is masked. The state stores the last observed native alpha and an ownership bit. Before each outer original layout/window callback it returns its owned alpha, so native code sees its original state and can write new values including zero. After original returns it reads the latest value and remasks only if still eligible. Native zero after original causes the overlay to be removed, not an unconditional restore to one. A detectable external nonzero alpha is never clobbered during restore. Two hooked Dock ancestors cannot claim the same material simultaneously.

A native write of **exactly zero outside an observed Dock callback** is indistinguishable from our mask; this is a documented ownership-observation limit, not a global setter hook. Device testing is required for native alpha animations and other tweaks modifying the same material.

Policy for temporary window loss: restore native alpha and remove the glass view immediately after original `didMoveToWindow`, retaining only the state record. Reattachment recreates the overlay using current native geometry and alpha. Disable, unsupported geometry, background replacement or Reduce Transparency likewise restores owned changes. Darwin preference updates iterate already-tracked weak Dock instances on the main queue, without respring. Reduce Transparency changes use NSNotificationCenter on the main queue.

## Preferences and package

One Enable switch (default true), no appearance modes and no GlassSwitchDock preferences. PreferenceLoader's entry includes `isController=true` and points to `GPDRootListController` inside `GlassPlatterDockPrefs.bundle`. The controller uses the inherited PSListController specifier cache through KVC, with a two-row fallback, and implements CFPreferences read/write plus Darwin notification. There is no assumed private superclass ivar offset. No icon asset, placeholder or Icon package field is supplied; user preview/selection is still required before adding one.

Manual-only workflow, no push/PR/schedule triggers, no release/upload-to-repository/apt actions. `all` is the default build choice. Real CPU subtype checks reject arm64 relabelled as arm64e. Rootless packages stage under `var/jb`; RootHide arm64e packages stage root-relative with explicit roothide and mobilesubstrate dependencies. Swift and ObjC compile/link via xcrun; final Swift linkage uses the Swift driver rather than guessing compatibility archives. The Preference framework link-only stub describes an existing runtime framework and is not shipped. No RootHide symbol or custom file path is used, so no unused RootHide dylib is forced into either binary. Pure Python writes Debian ar + tar.gz containers, avoiding macOS ar. Package metadata, licenses, filter, controller binary, Info.plist and Root.plist are staged; no postinst restarts anything.

## What the evidence does not establish

The Linux clang SDK parse uses a declaration shim for the generated Swift header. It checks Objective-C syntax only, not Swift-generated selector availability. Host C tests execute the same geometry header used at runtime. Python lifecycle tests are explicit substitutes, not execution of UIKit or SpringBoard. Debian tests use text-only fixtures, not a built plugin. 0.1.0 passed native build/link/sign checks but failed the user device observation. Native 0.1.1 evidence is tracked separately. iOS loading, real Dock recognition, visual matching, drag/rotation/window animations and native performance still require device verification. No install, injection, respring, release or apt publication is performed by this correction.

## License and modification notice

New integration, preferences, tests and tooling: Copyright 2026 Ning, Apache-2.0. Upstream `GlassPlatterView.swift`, `LICENSE`, and `NOTICE` are copied byte-for-byte; their Git blobs and SHA256 are recorded in `Vendor/GlassPlatter/UPSTREAM.json`. Integration is implemented in new files rather than modifying the upstream renderer. The original ning682/GlassPlatter repository was only read. Existing prior-session download files remain outside this new project.
