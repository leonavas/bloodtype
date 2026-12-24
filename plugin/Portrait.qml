import QtQuick
import QtQuick.Window
import Quickshell.Widgets
import qs.Commons
import "lib/Bar.js" as Bar

ClippingRectangle {
  id: root

  property var face: ({})
  property string fontFamily: Style.font.family
  readonly property bool channel: root.face.kind === "channel" || root.face.kind === "private"

  implicitWidth: Style.space(30)
  implicitHeight: implicitWidth
  radius: root.face.net === "slack" ? Math.round(width * 0.24) : width / 2
  color: picture.status === Image.Ready ? "transparent" : Bar.color(root.face.plate, "#30333a")

  Text {
    anchors.centerIn: parent
    visible: picture.status !== Image.Ready
    textFormat: Text.PlainText
    text: root.face.kind === "channel" ? "#" : root.face.kind === "private" ? "󰌾" : Bar.clip(root.face.initials, 3)
    color: Bar.color(root.face.ink, "#d5d8df")
    font.family: root.fontFamily
    font.pixelSize: Math.round(root.height * (root.channel ? 0.5 : 0.38))
    font.bold: true
  }

  Image {
    id: picture
    anchors.fill: parent
    source: Bar.picture(root.face.pic)
    sourceSize.width: Math.round(root.width * Screen.devicePixelRatio)
    sourceSize.height: Math.round(root.height * Screen.devicePixelRatio)
    fillMode: Image.PreserveAspectCrop
    asynchronous: true
    smooth: true
  }
}
