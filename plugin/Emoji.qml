import QtQuick
import QtQuick.Window
import qs.Commons
import qs.Commons as Commons
import "lib/Bar.js" as Bar

// An emoji as its character, or as its picture for the ones that a workspace adds.
Item {
  id: root

  property var emoji: ({})
  property int size: Style.font.bodySmall
  property color color: Commons.Color.foreground
  property string fontFamily: Style.font.family
  property bool textOnly: false

  readonly property string source: Bar.picture(root.emoji.p)
  readonly property bool drawn: root.source !== "" && !root.textOnly && picture.status !== Image.Error
  readonly property bool settled: root.source === "" || picture.status === Image.Ready || picture.status === Image.Error

  implicitWidth: root.drawn ? Math.round(root.size * 1.25) : label.implicitWidth
  implicitHeight: root.drawn ? Math.round(root.size * 1.25) : label.implicitHeight
  width: implicitWidth
  height: implicitHeight

  AnimatedImage {
    id: picture
    anchors.fill: parent
    visible: root.drawn
    source: root.source
    playing: visible && root.emoji.moves === true
    fillMode: Image.PreserveAspectFit
    asynchronous: true
    smooth: true
  }

  Text {
    id: label
    anchors.centerIn: parent
    visible: !root.drawn
    textFormat: Text.PlainText
    text: Bar.clip(root.emoji.t, 40)
    color: root.color
    font.family: root.fontFamily
    font.pixelSize: root.size
  }
}
