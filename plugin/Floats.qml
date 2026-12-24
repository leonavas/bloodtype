import QtQuick
import Quickshell
import qs.Commons

// Reactions that rise out of the icon, away from the edge of the bar. It takes no clicks.
PopupWindow {
  id: root

  required property Item widget
  property string edge: "top"
  property int barSize: 26
  property string fontFamily: Style.font.family

  property int flying: 0
  property int queued: 0

  readonly property bool sideways: root.edge === "left" || root.edge === "right"
  readonly property int direction: root.edge === "bottom" || root.edge === "right" ? -1 : 1
  readonly property int size: Math.round(Math.max(18, Style.bar.iconCanvas * 1.35))
  readonly property int pad: Math.round(root.size * 0.25)
  readonly property int travel: Math.round(root.barSize / 2 + Style.space(34))
  readonly property int along: root.travel + root.size + root.pad * 2
  readonly property int across: root.size * 2
  readonly property int start: root.direction < 0 ? root.along - root.size - root.pad : root.pad

  function add(emoji) {
    if (root.queued >= 5 || Style.duration(100) === 0) return
    if (one.createObject(layer, { emoji: emoji, delay: root.queued * 220 })) {
      root.queued += 1
      root.flying += 1
      batch.restart()
    }
  }

  Timer { id: batch; interval: 1200; onTriggered: root.queued = 0 }

  visible: root.flying > 0
  color: "transparent"
  implicitWidth: root.sideways ? root.along : root.across
  implicitHeight: root.sideways ? root.across : root.along
  mask: Region {}

  anchor {
    window: root.widget.QsWindow.window
    adjustment: PopupAdjustment.Slide
    edges: Edges.Top | Edges.Left
    gravity: Edges.Bottom | Edges.Right
    rect.width: 1
    rect.height: 1

    onAnchoring: {
      var window = root.widget.QsWindow.window
      if (!window) return
      var center = window.contentItem.mapFromItem(root.widget, root.widget.width / 2, root.widget.height / 2)
      var offset = root.start + root.size / 2
      root.anchor.rect.x = Math.round(root.sideways ? center.x - offset : center.x - root.across / 2)
      root.anchor.rect.y = Math.round(root.sideways ? center.y - root.across / 2 : center.y - offset)
    }
  }

  Item { id: layer; anchors.fill: parent }

  Component {
    id: one

    Item {
      id: bubble

      property var emoji: ({})
      property int delay: 0
      property bool late: false

      width: root.size
      height: root.size
      x: root.sideways ? root.start : (root.across - root.size) / 2
      y: root.sideways ? (root.across - root.size) / 2 : root.start
      opacity: 0
      scale: 0.8

      Emoji {
        id: glyph
        anchors.centerIn: parent
        emoji: bubble.emoji
        size: Math.round(root.size / 1.25)
        textOnly: bubble.late
        fontFamily: root.fontFamily
      }

      Timer { interval: 2500; running: !glyph.settled; onTriggered: bubble.late = true }

      SequentialAnimation {
        running: glyph.settled || bubble.late
        PauseAnimation { duration: bubble.delay }
        PropertyAction { target: bubble; property: "opacity"; value: 1 }
        ParallelAnimation {
          NumberAnimation { target: bubble; property: root.sideways ? "x" : "y"; to: root.start + root.direction * root.travel; duration: Style.duration(1400); easing.type: Easing.OutCubic }
          NumberAnimation { target: bubble; property: "scale"; to: 1.35; duration: Style.duration(1400); easing.type: Easing.OutCubic }
          NumberAnimation { target: bubble; property: "opacity"; to: 0; duration: Style.duration(1400); easing.type: Easing.InQuad }
        }
        onFinished: {
          root.flying = Math.max(0, root.flying - 1)
          bubble.destroy()
        }
      }
    }
  }
}
