import QtQuick
import Quickshell
import Quickshell.Io
import "lib/Bar.js" as Bar

// The line to the app. No network and no account data here: see PROTOCOL.md.
Item {
  id: root

  property string command: "bloody"
  property var options: ({})
  property var card: ({ open: false })
  // Only one copy of the widget writes the shell's settings.
  property bool primary: true

  readonly property string testSocket: Quickshell.env("BLOODY_SOCKET") || ""
  readonly property string path: testSocket !== "" ? testSocket : (Quickshell.env("XDG_RUNTIME_DIR") || "/nonexistent") + "/bloody-chat/app.sock"

  property bool online: false
  property bool starting: false
  property bool missing: false
  property string refused: ""
  property var facts: ({})
  property var content: ({})
  property var waiting: []

  signal reaction(var emoji)
  signal settingChanged(string key, var value)

  function send(request) {
    if (!root.online) return false
    var line = JSON.stringify(request)
    if (line.length > 8192) return false
    socket.write(line + "\n")
    socket.flush()
    return true
  }

  // With the app closed, the request starts it and goes out when it answers.
  function ask(request) {
    if (root.send(request)) return
    root.waiting = root.waiting.concat([request]).slice(-4)
    root.start(["--hidden"])
  }

  function start(args) {
    if (root.starting) return
    root.missing = false
    root.starting = true
    startLimit.restart()
    launcher.command = ["sh", "-c",
      'PATH="$HOME/.local/bin:$PATH"; command -v "$0" >/dev/null 2>&1 || exit 127; '
      + 'if [ -S "$XDG_RUNTIME_DIR/systemd/private" ] && command -v uwsm-app >/dev/null 2>&1; then exec setsid -f uwsm-app -- "$0" "$@"; fi; exec setsid -f "$0" "$@"',
      root.command].concat(args)
    launcher.running = true
  }

  function read(line) {
    var x = Bar.parse(line)
    if (!x) return
    if (x.e === "hello") {
      root.online = true
      root.starting = false
      root.missing = false
      root.refused = ""
      if (root.card.open) root.send(root.card)
      var late = root.waiting
      root.waiting = []
      late.forEach(function(r) { root.send(r) })
    } else if (x.e === "state") {
      root.facts = x
    } else if (x.e === "card") {
      root.content = x
    } else if (x.e === "reaction") {
      root.reaction(x)
    } else if (x.e === "setting") {
      if (root.primary) root.settingChanged(String(x.key || ""), x.value)
    } else if (x.e === "error" && !root.online) {
      root.refused = Bar.clip(x.text, 120)
    }
  }

  onOptionsChanged: root.send({ op: "options", options: root.options })
  onCardChanged: {
    if (!root.card.open) root.content = ({})
    root.send(root.card)
  }

  // The app keeps this file while it is open, so that a closed app does not fill the log with refused connections.
  FileView {
    id: mark
    path: root.path.replace(/\.sock$/, ".open")
    printErrors: false
    onLoaded: if (!socket.connected) socket.connected = true
  }

  Socket {
    id: socket
    path: root.path
    parser: SplitParser { onRead: function(line) { root.read(line) } }
    onConnectionStateChanged: {
      if (socket.connected) {
        socket.write(JSON.stringify({ op: "hello", v: 1, options: root.options }) + "\n")
        socket.flush()
      } else {
        root.online = false
        root.facts = ({})
        root.content = ({})
      }
    }
  }

  Timer {
    interval: root.starting ? 250 : 2000
    repeat: true
    running: !socket.connected
    onTriggered: mark.reload()
  }

  Timer {
    id: startLimit
    interval: 15000
    onTriggered: root.starting = false
  }

  Process {
    id: launcher
    onExited: function(code) {
      if (code !== 127) return
      root.missing = true
      root.starting = false
      root.waiting = []
    }
  }
}
