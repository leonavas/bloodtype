import QtQuick

// Digits centred by their ink, not by their advance width.
Text {
  id: root

  TextMetrics {
    id: ink
    font: root.font
    text: root.text
  }
  readonly property rect box: ink.tightBoundingRect

  textFormat: Text.PlainText
  x: Math.round((parent.width - box.width) / 2 - box.x)
  y: Math.round((parent.height - box.height) / 2 - (baselineOffset + box.y))
}
