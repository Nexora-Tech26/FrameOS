import QtQuick
Rectangle {
 id: root
 color: "#1c1d22"
 function onActivate() { motion.start() }
 function onLeave() { motion.stop() }
 Column {
  anchors.centerIn: parent
  spacing: 22
  Rectangle {
   id: mark
   width: 100; height: 100; radius: 32
   anchors.horizontalCenter: parent.horizontalCenter
   color: "#1764e8"
   Text { anchors.centerIn: parent; text: "F"; color: "white"; font.pixelSize: 64; font.weight: Font.DemiBold }
   SequentialAnimation on opacity {
    id: motion; running: false; loops: Animation.Infinite
    NumberAnimation { to: 0.72; duration: 1300; easing.type: Easing.InOutQuad }
    NumberAnimation { to: 1; duration: 1300; easing.type: Easing.InOutQuad }
   }
  }
  Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Installing FrameOS"; color: "#f1f2f6"; font.pixelSize: 28; font.weight: Font.DemiBold }
  Text { anchors.horizontalCenter: parent.horizontalCenter; text: "A simpler desktop. A better everyday experience."; color: "#aeb4c2"; font.pixelSize: 14 }
  Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Keep your computer connected to power."; color: "#aeb4c2"; font.pixelSize: 13 }
 }
}
