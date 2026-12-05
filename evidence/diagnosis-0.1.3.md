# 0.1.3 Dock discovery correction

The user reports no effect with installed 0.1.2. Device Info.plist was read and identified 0.1.2; this does not establish that SpringBoard loaded the dylib. No runtime hook log or view-tree dump was available in this correction.

Source defects addressed:
- Property-only lookup missed structurally present material backgrounds if private property names differ. Discovery now walks the Dock subtree up to four levels/64 nodes, stops below an accepted material root, excludes known foreground branches, and rejects ambiguity or traversal overflow.
- Public CALayer capsule evidence was mandatory even for the explicitly supported SBFloatingDockPlatterView, although private material clipping need not expose it. That named host now allows the upstream capsule renderer after all size/window/foreground/transform/containment guards pass. Generic SBDockView still requires actual capsule evidence. This is an intentional supported-host fallback, not a proof that every native private shape is exactly a capsule.
- Only parent lifecycle callbacks were observed. MTMaterialView layout/window callbacks now resolve the nearest supported Dock ancestor; unrelated materials are untouched. The reentrancy key and state refer to that Dock, not the material. Existing visible Docks are seeded once using a bounded window traversal.

Upstream GlassPlatter rendering is unchanged; no icon, touch, native mask or native geometry mutation is introduced. The existing alpha ownership limitations and potential conflicts with other tweaks remain. The user has authorized one build, not device installation, injection, respring or publication.

Tests: portable C executes the production shape policy; the macOS Foundation fixture extracts and executes shipping discovery and ancestor functions with a fixture-only geometry predicate. It tests propertyless material, wrapper, nested material, ambiguity, foreground exclusion, traversal overflow, depth limit and ancestor resolution. It is not a UIKit/SpringBoard execution or proof of device effect.
