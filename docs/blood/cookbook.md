# Blood cookbook

For Blood v0.0.22. Every snippet comes from code in `spike/` that compiles. Read `capabilities.md` first to know what is missing.

## Commands

```sh
cd /home/leonavas/projects/personal/bloody-chat
. ./env.sh                                   # blood on PATH, BLOOD_CC for wgpu

blood check                                  # types, ownership, effects. About 2 s
blood build spike.text.main -o /tmp/text     # optimized
blood build spike.text.main --dev -o /tmp/text
blood test spike                               # files named *_tests.blood
blood pkg lock                               # after a change to external deps. Needs network
```

- Entry points: `spike.hello.main`, `input`, `text`, `media`, `list`, `overlay`, `sys`, `bench`.
- `blood pkg lock` writes `~/.cache/blood/pkgs`. Set `BLOOD_PKG_CACHE` to use another folder.
- Look things up: `blood map 'ui.View.*' --sig`, `blood show ui.Style`, `blood guide list`. For a package you have not added, run them in a clone of `github.com/anomalyco/blood` at tag `v0.0.22`.

## Check a screen without a window

```sh
/tmp/text --script steps.txt          # headless, 2x scale
/tmp/text --live --script steps.txt   # same steps on a real window; `shot` does nothing here
```

```
wait 200
click 100 200
text olá 😀
key enter shift
rclick 420 120
wheel 300 400 -100
shot /tmp/a.png
quit
```

- Coordinates are logical points; the PNG has 2 pixels for each. A negative wheel goes up.
- To see a motion, put `wait 90` before `shot`. To see the end, put `wait 700`.
- `text` keeps spaces at the end of the line.
- `--headless-render out.png` is built into `ui`. It also clicks and types by itself, so prefer `--script`.

For Wayland itself (dead keys, drop, clipboard, scale) use a hidden compositor, not the desktop:

```sh
tools/nested.sh start; . /tmp/bloody-nested/env
/tmp/text & 
printf 'move 200 100\npress right\nrelease right\nfinger 0 12\nstop\n' | /tmp/bloody-nested/vptr 1280 800
wtype -k Shift_L; wtype -k dead_acute -k a     # the first key of wtype can be lost
grim /tmp/shot.png
tools/nested.sh stop
```

## Project layout

```
workspace.blood          Workspace { members: ["app", "pkg/native", "pkg/ui", "pkg/ui/app", ...] }
app/package.blood        the program
pkg/ui, pkg/abi          copy of upstream with our patches; must stay at pkg/...
pkg/native               C shim: child processes, folder watch, one instance, thread waker
pkg/rich                 mixed text: wrap, links, pills, images, selection
pkg/feed                 chat list
pkg/omarchy              palette, font, theme folder
patches/                 diff of pkg/ui against v0.0.22
```

```blood
Package {
    name: "spike"
    entry: "spike.hello.main"
    deps: [
        Dep { name: "ui", allow_ffi: true }
        Dep { name: "ui.app", allow_ffi: true }
        Dep { name: "native", allow_ffi: true }
        Dep { name: "image", source: .Blood, caps: [] }
    ]
}
```

A package with C code:

```blood
Package {
    name: "native"
    caps: []
    deps: []
    ffi: .Some { value: Ffi {
        symbols: ["native_*"]
        common: Link {}
        linux: Link { c_sources: ["native.c"], include_dirs: ["."], c_flags: ["-std=gnu23"] }
    } }
    batches: [Batch { name: "source", include: ["pkg/native/*.blood"] }]
}
```

```blood
pub shareable extern service Sys {
    fn close(fd: i32) = "native_close"
    priv fn read(fd: i32, mut buf: [u8]) -> i64 = "native_read"   // C: (int32_t, uint8_t *, uint64_t)
}
```

`shareable` lets worker threads call it.

## Program skeleton

```blood
namespace demo

@derive(Copy, Eq) pub enum Win { Main }
pub enum Msg { Add, Copy }
pub struct State { n: u64 = 0, copy: Option<str> = .None }

fn shell(_s: State, mut sh: ui.app.Shell<Win, Msg>) { sh.window(.Main, "Demo", 480.0, 320.0) }

fn draw(_w: Win, s: State, mut v: ui.View<Msg>) {
    v.col("root", ui.Box { h: .Fill, gap: 8.0, pad: ui.Insets.all(16.0) }) { mut v =>
        v.label("count ${s.n}")
        v.button("add", "Add", .Add)
        v.key(ui.KeyIn.Char { ch: 'c' }, ui.Mods { cmd: true }, .Copy)
    }
}

fn on(mut s: State, move msg: Msg, mut _c: ui.Cmds<Msg>) {
    match msg { .Add => s.n += 1, .Copy => s.copy = .Some("${s.n}") }
}

pub fn main() -> u8 {
    provide { ui.WindowHost, ui.WaylandHost, native.Sys, std.sys.Host } {
        ui.WaylandHost.set_app_id("bloody-chat")
        let s = State {}
        let r = ui.app.Runner.open<Win, Msg>()
        defer r.close()
        while r.next(mut s, shell, draw, on) {
            if s.copy is .Some(t) { r.with_window(.Main) { mut w => let _ = w.clipboard_write(t) }; s.copy = .None }
        }
        0
    }
}
```

- `draw` is pure. It cannot call the host.
- `on` changes state. Put the services it uses in `needs { ... }`.
- Clipboard, cursor, image upload, screenshot and show or hide need the window. Write the wish in `State` and do it in the loop, as `copy` above. After a change to state in the loop, call `r.invalidate(.Main)`.
- `Mods.cmd` is Ctrl on Linux, `opt` is Alt, `ctrl` is Super.

## Wake the UI

```blood
sh.fd(s.helper.fd, .Helper)                          // readable: child, socket, folder watch
sh.every("tick", std.time.seconds(1), .Tick)
if s.due > 0 { sh.at("theme", s.due, .ThemeRead) }   // one time, due in monotonic ns
```

Stop declaring one and it stops. Do not declare the descriptor of a closed child: it is always readable.

A helper process that speaks lines:

```blood
let helper = native.Child.spawn(["python3", "-u", "helper.py"])
s.helper.send("{\"op\":\"list\"}")
.Helper => for l in s.helper.lines() { s.handle(l) }
```

`send` keeps what the pipe did not take. Call `flush()` from a short timer while it returns true. The kernel writes and reads never block.

Work on another thread:

```blood
fn worker(jobs: std.sync.Channel<Job>, done: std.sync.Channel<Done>, waker: native.Waker) needs { std.sys.Fs, std.sys.Clock, native.Sys } {
    loop {
        try {
            let d = decode(jobs.recv()?)
            let _ = done.try_send(move d)
            waker.notify()
        } catch { std.sync.ChannelClosed { .. } => return }
    }
}
```

Start it with `let w1 = fork { worker(jobs, done, waker) }` in a `scope`, provide `std.tasks.PoolTasks`, and declare `sh.fd(waker.read_fd, .Decoded)`. At the end close `jobs`, then `std.tasks.Task.join_ok(move w1)`. See `spike/media.blood`.

## Text

```blood
let spans: Vec<rich.Span> = [
    rich.Span { text: "Hi ", font: ui.Font.sized(15.0, ui.FACE_REGULAR), color: ink },
    rich.Span { text: "@Marina", font: ui.Font.sized(15.0, ui.FACE_SEMIBOLD), color: blue, bg: .Some(tint), atom: true, link: 2 },
    rich.Span { text: ":pic:", font: ui.Font.sized(15.0, ui.FACE_REGULAR), color: ink, atom: true, image: img },
]
let l = rich.layout(mut v, spans, 420.0, 22.0)       // last argument, max lines, is optional
v.stack("msg", ui.Box { w: .Fixed(420.0), h: .Fixed(l.h) }) { mut v =>
    rich.paint(mut v, spans, l, (a, b), selection)
    rich.pictures(mut v, spans, l)
}
```

- In `draw`, measure with `v.measure_text`. In `on`, use `rich.layout_host` and `rich.hit` with `r.window_handle(.Main)` kept in state.
- `ui` retries `draw` at most 4 times to learn widths. Do not measure a string that depends on another width in a long chain.
- The composer keeps a pill as one U+FFFC in its text and the names in order. See `spike/text.blood`.
- Register the user's font with `r.font(ui.FACE_USER, "Maple Mono NF")`.

## Images

```blood
let img = image.decode(raw.view_of(), image.Caps.default())?
let small = image.resample(img, 192, 192, .Box)?
r.with_window(.Main) { mut w => s.id = w.upload_image(small.pixels.view_of(), 192, 192) }

let round = v.style(ui.Style { corners: .Circle, clip_children: true })
v.stack("av", ui.Box { w: .Fixed(96.0), h: .Fixed(96.0), style: round }) { mut v =>
    v.image("i", ui.Size { w: 96.0, h: 96.0 }, s.id)
}
```

- For Slack use `corners: .Rounded, radius: 8.0`.
- There are no mipmaps. Resample to points times scale before upload.
- Video: `ffmpeg ... -f rawvideo -pix_fmt rgba -` through `native.Child.bytes`, then `s.id = w.replace_image(s.id, frame, w, h)`.

## Chat list

```blood
let f = feed.Feed.new([60.0 for _ in rows], height)      // guesses
v.list("feed", ui.Box { h: .Fixed(height), style: clip }, s.f.list.shown()) { mut v =>
    for i in at.first..at.end { row(s.rows[i], mut v) }   // exactly one node for each row
}
v.on_input() { move e => match e.kind { .Wheel { dx: _, dy, precise } => .Send(.Wheel(dy, precise)), _ => .Pass } }
```

In the loop: `if s.f.sync(mut r, .Main) { r.invalidate(.Main) }`. In `shell`: `if s.f.gliding { sh.every("glide", std.time.millis(4), .Glide) }`.

`Feed` has `push`, `prepend`, `show_row`, `wheel`, `step`. It has no insert or remove in the middle yet: rebuild it with `Feed.new`. `sync` finds the list by its number of rows, so two lists with the same count in one window can be mixed up.

## Overlays and motion

```blood
let st = v.style(ui.Style {
    overlay: true, bg: .Some(surface), radius: 10.0
    shadow_blur: 28.0, shadow_dy: 10.0, shadow_alpha: 0.45
    fade_enter: true, fade_exit: true, enter_dy: -6.0, animate: true
})
```

- Position: a full-size `stack`, and inside it a `col` with `pad: ui.Insets { left: x, top: y }`.
- Close on a click outside: a full-size `rect` below the menu with `v.on_click(.Close)`.
- Put `v.key(.Escape, ...)` inside the overlay. The layer that covers the window turns off shortcuts outside it.
- `animate: true` moves a node to its new place. `v.shared("thumb3")` on two nodes in turn makes one grow from the other; leave an empty box of the same size where the first one was.
- `v.spring("grow", target, ui.motion.SNAP)` gives a number to use in the layout.
- Reduced motion: `WindowSpec.motion: .Reduced`.
- Tooltip: save the hover time in state and use `sh.at` 350 ms later.

## Input

`v.on_input() { move e => ... }` belongs to the node that was just closed. Answer `.Send(msg)`, `.Take` or `.Pass`. Use `.Pass` for keys you do not handle, or shortcuts stop working. A composing accent arrives as `.Composing`, the result as `.Text`.

Dropped files: declare `sh.fd(ui.WaylandHost.drop_fd(), .Drop)` and read it with `native.Child.of_fd(fd)`. Lines are `enter X Y`, `move X Y`, `leave`, `drop X Y URI...`, with tabs. URIs are percent-encoded.

## Omarchy theme

- Colors: `~/.local/state/omarchy/current/theme/colors.toml`. Name: `../theme.name`. `~/.config/omarchy/current` does not exist here.
- Omarchy swaps the whole `theme` folder. Watch `current`, not the file: `native.watch_dir(omarchy.current_dir())`. Wait 60 ms after an event, then `omarchy.load`. When it gives `.None`, keep the old palette.
- Use `mode` for light or dark, not the name: `shire-light` has `mode = "dark"`.
- Some values are not colors, for example `hyprland_active_border`.
- Font: `omarchy.mono_font()`, from `fc-match monospace`.
- Test with a copy: `BLOODY_THEME_DIR=/tmp/copy`. Never change the user's theme.

## Compiler errors we hit

| Message | Fix |
|---|---|
| `external dependency needs blood pkg lock` | Run `blood pkg lock` |
| `webgpu.h is outside package root` | `ui` must be a workspace member, not `source: .Blood` |
| `dependency 'verify' is not a workspace member` | Delete `test_deps` and the `tests` batch in the copied manifest |
| `Batch has no field 'files'` | The field is `include` |
| `trailing brace closure cannot be written unparenthesized in a condition` | In `while` and `if`, pass a function by name |
| `the language reserves copy and clone as method names` | Use another name |
| `pattern bindings cannot be marked mut` | You cannot change a value inside an `Option` in place. Keep the value itself, with a flag |
| `field_default: a field default must be a closed value` | No tuples as defaults. Use two fields |
| `takes argument by move, but this argument is view` | Add `move` or `.clone()` |
| `view_escapes` | Add `from {}` to a function that returns a plain value, or call the host directly |
| `linear_not_consumed` for a `fork` | Keep the task and `join_ok(move t)` |
| `linear value db must be consumed before scope exit` | `defer bsqlite.Database.close(move db)` right after open, because `?` can leave early |
| `unhandled_failure: std.Vec.remove raises NotFound` | `try { ...? } catch { std.NotFound { .. } => {} }` |
| `leading-dot call .Some has no expected type` | Give the variable a type |
| `expected std.Vec<T>, found [T; 1]` | `let x: Vec<T> = [...]` |
| `service_wiring` | Add the service to `needs`, or to `provide` in `main` |
| `ambiguous_provider` | Two layers give the same service |

No compiler error, but wrong:

- `std.sys.argv_command` throws standard output away. Use `std.sys.command` and `std.sys.arg`.
- `std.sys` has no long-lived piped child. Use `native.Child`.
- `http` refuses `http://` and private addresses unless the config allows them.
- A `str` slice such as `s[a..b]` is a view. Write `.clone()` to keep it.

## Fast frames

- Give rows a memo: `v.row_rev(key, rev, box)`. Raise `rev` when the row changes. Colors and hover state from outside must be part of `rev` too.
- Draw only `at.first..at.end`.
- Keep decoding, JSON over about 1 MB and SQLite writes out of `on`.
- Use `Doc` and not `Value` for large JSON: 4 ms against 24 ms for 6.3 MB.
- Do not use `sh.frame()` or a fast `every` while nothing moves. Idle must cost no CPU.
- `Bytes.consume` moves the rest of the buffer. Take many lines, then consume one time.
- Limits: 4096 images, 32,768 glyphs, 16,384 clips, 16 windows, 255 layers.
