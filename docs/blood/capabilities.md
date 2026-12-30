# Blood 0.0.22 on this machine: what works (the project now uses 0.0.28; not tested again)

Checked on 2026-12-24 with the code in `spike/`. Machine: Omarchy, Hyprland 0.57.2, 3440x1440 at 100 Hz, scale 1.6, RTX 4070 Laptop.

"Works" means a spike ran and its output was looked at. "Patched" means it works only with the `ui` copy in `pkg/ui` (diff: `patches/ui-v0.0.28.patch`). "Not tested" means the code is there and nobody ran it.

| # | Item | Verdict | Evidence | What to do |
|---|---|---|---|---|
| 1 | Build and run a window | Works with workaround | `ui` as a `.Blood` dependency does not build: the compiler refuses the wgpu headers under `$HOME`. As a workspace member it builds | Keep `ui` in `pkg/ui` |
| 1 | Headless PNG | Works | All spikes, `--script` | `spike/harness.blood` |
| 1 | Scripted click, right click, wheel, key, text | Works | `spike.input` log | Same script on a real window with `--live` |
| 1 | Build time | Works | Cold hello 4.4 s; with image, svg and sqlite 9.2 s; one-line edit 1.2 to 2.7 s | |
| 2 | Font by family or file, weights | Works | `spike.sys` draws in Maple Mono NF | `Runner.font(face, family)` |
| 2 | Color emoji: ZWJ, flags, skin tones, keycaps | Patched | `spike.hello`, `spike.text` | `emoji_linux.c`, RGBA atlas |
| 2 | Fallback fonts (CJK, Arabic, symbols) | Patched, with a limit | `spike.hello` | A fallback character is drawn one at a time. Arabic letters are shaped only when the main font has them. Up to 24 fallback fonts |
| 2 | Mixed styles, links, pills, inline images, wrap, ellipsis | Works with own package | `spike.text` | `pkg/rich` |
| 2 | Select with the mouse and copy | Works with own package | `spike.text`; `wl-paste` gave the selected text | `rich.hit` in `on`. Selection across messages is not written |
| 3 | PNG, JPEG, WebP, GIF, SVG from disk | Works | `spike.media`: 1600x1000 JPEG to 192x192 in 6 ms | Packages `image`, `svg` |
| 3 | Animated GIF | Not tested | `image.gif_open` and `gif_next` exist; only the first frame was drawn | Or use ffmpeg, as for video |
| 3 | Animated WebP | Missing in `image` (first frame only) | README of `image` | ffmpeg 9.1 lists a `webp_anim` decoder. Pipe raw frames as for video. Not tested |
| 3 | Circle and rounded images | Works with workaround | `spike.media` | `radius` on an image does nothing. Clip in a parent with `clip_children` |
| 3 | Decode off the UI thread | Works | `spike.media`, two workers | `fork`, `Channel`, `native.Waker` |
| 3 | Video frames | Works with workaround | 640x360 at 60 fps, 0.3 ms for each upload | `replace_image` each frame. `upload_external` is a stub on Linux |
| 3 | Number of images | Patched | 256 raised to 4096. The new limit was not filled in a test | Release images that leave the screen |
| 4 | 10,000 rows of different heights | Works | `spike.list`: worst turn 1.6 ms headless; on Hyprland the longest gap between commits was 11.2 ms at 100 Hz | `pkg/feed` over `ui.VList` |
| 4 | Start at the bottom, scroll to a row | Works | `spike.list` pictures | `Feed.new`, `Feed.show_row` |
| 4 | Add history above with no jump | Works | 0 different pixels before and after, two times | `Feed.prepend` |
| 4 | Kinetic scroll | Patched | Virtual touchpad in nested sway | A real touchpad was not tested |
| 5 | Multiline editor with pills and emoji | Works with own code | `spike.text` composer | Undo, up/down, word jumps and mouse drag in the composer are still to write |
| 5 | Dead keys and ç | Works | Nested sway, `us intl`: á ã ç | |
| 5 | Input method (fcitx) | Not tested | The patch turns on text-input-v3 at build time, with the generated protocol files | Test by hand on the desktop before you rely on it. To turn it off, delete `third_party/text-input-unstable-v3-*` |
| 5 | Text clipboard | Works | Both directions with `wl-copy` and `wl-paste` | |
| 5 | Image clipboard | Works with workaround | `wl-copy` and `wl-paste` kept a PNG byte for byte. Not called from Blood yet | Run them through `native.Child` |
| 5 | Drop files on the window | Patched | GTK source in nested sway gave the two URIs | `WaylandHost.drop_fd` |
| 5 | Drag files out of the window | Missing | No code for it | Needs a new C function |
| 5 | Right and middle click, horizontal scroll | Patched | `spike.input` live | |
| 5 | Shortcuts, hover, focus | Works | `spike.input`, `spike.overlay` | A focused input that answers `.Send` to a key hides the shortcut |
| 5 | Cursor shapes | Works | 5 shapes: default, pointer, text, two resize | `Window.set_cursor` between turns |
| 6 | Menu, modal, tooltip, z-order, shadow, opacity | Works | `spike.overlay` | `overlay: true`. `ui.kit` has only its own Dark and Light, so write our own |
| 6 | Blur | Missing on Linux | `frost` is for macOS | Use a dim layer |
| 6 | Springs, enter, exit, reorder, shared element | Works | `spike.overlay` pictures in the middle of the motion | |
| 6 | Reduced motion | Not tested | `WindowSpec.motion` is declared from state in `spike.overlay`; the script never switched it | |
| 7 | Long-lived child with lines both ways | Works with own shim | `spike.sys` with a Python echo | `std` has no piped child. `native.Child` |
| 7 | Wake the UI from a file descriptor | Works | Child, watch, socket, worker thread | `Shell.fd` |
| 7 | Unix socket, watch a folder, timers | Works | `spike.sys` | `native`, `Shell.every`, `Shell.at` |
| 7 | JSON | Works | 6.3 MB, 50,000 objects: `Value` 24 ms, `Doc` 4 ms | Use `Doc` for large payloads |
| 7 | SQLite | Works | `bsqlite`: 10,000 inserts 38 ms, page of 50 rows 74 us; `sqlite3` said the file was ok | Pure Blood, no `REGEXP`, no recursive `WITH` |
| 7 | HTTP | Works in clear text | Local server, status 200 | TLS is not audited. Keep the network in the Go and Python helpers |
| 8 | App id, title | Patched | `swaymsg` showed `bloodtype` | `WaylandHost.set_app_id` before opening |
| 8 | Transparent window | Patched | Pixel 15,15,17 over black, 17,17,19 when opaque | `WaylandHost.want_transparent(1)`. Hyprland blur behind it was not looked at |
| 8 | Two windows, hide, show | Works | Nested sway | |
| 8 | One instance | Works with own shim | Second launch printed "already running", first got `show` | `native.single_instance`. Wayland may still refuse to give focus |
| 8 | Fractional scale | Patched | Hyprland sent 1.6 and the viewport was set. At 1.5, a 720x480 window used a 1080x720 buffer | `WindowInfo.scale` still said 2.0; do not use it |
| 9 | Read the Omarchy theme and font | Works | `spike.sys` | `pkg/omarchy` |
| 9 | Follow a theme change | Works | On a copy of the folder, with the folder swapped | `BLOODY_THEME_DIR` points at a copy |
| - | Screen reader | Missing on Linux | No AT-SPI in the host | |
| - | Notifications, tray | Not tested | `ui.desktop` answers `Unsupported` on Linux | `notify-send` or D-Bus from a helper |

## Costs

- Idle: 0 CPU ticks in 2 s with two windows open. Memory: 257 MB resident with two windows, mostly the graphics driver by our guess.
- The binary is 1.5 to 3.2 MB. `.blood` grew to 408 MB; it is a build cache and is in `.gitignore`.

## Risks

- Blood is new and changes. Keep v0.0.28 and move the patch by hand when you update.
- The patches live in C files of `ui`. Only Wayland was run. X11 was not.
