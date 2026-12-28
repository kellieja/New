# Visual

## Direction

Use the project's own design system first. If a design skill such as `impeccable` is available, use it for direction and this page for checking.

Without one: choose one distinctive display face and one text face, one accent colour, and real spacing. Avoid the usual generated look: purple-to-indigo gradients, floating blurred blobs, emoji as bullets, rows of identical cards. Dark is a choice, not a default.

Motion: animate `transform` and `opacity`, keep feedback around 150-250ms, and respect `prefers-reduced-motion`.

## Screenshot check

1. Run the app and capture the main states (first view, active, dialog, scrolled) at phone width, 1440 and 2560.
2. Open every image and look. Check for clipped text, overlaps, missing images, weak contrast and sideways scrolling.
3. Fix everything found in one pass, then capture and look again.
4. Report what was viewed. A screenshot nobody opened proves nothing.

## Canvas or WebGL demo

- One HTML file, no outside assets.
- Cap device pixel ratio at 2 and frame time at 0.05s. Allocate nothing inside the frame loop.
- Smooth pointer movement with a damped spring. Handle touch as well as mouse.
- Handle resize, pause when the tab is hidden, and show a message if WebGL is missing.
- Start audio only after a click or tap, with a mute control.
- Measure the frame rate before claiming 60fps, and say on what hardware.
