import QtQuick 2.0
import SddmComponents 2.0

Rectangle {
    id: container
    // root element is automatically sized by SDDM

    TextConstants { id: textConstants }

    // Tło (Tapeta)
    Image {
        id: bgImage
        anchors.fill: parent
        source: config.background
        fillMode: Image.PreserveAspectCrop
    }

    // Półprzezroczysty Panel (Liquid Glass)
    Rectangle {
        id: loginPanel
        width: 380
        height: 480
        anchors.centerIn: parent
        radius: 24
        border.color: "#80FFFFFF" // Jasna ramka glassmorphism
        border.width: 1
        
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#702A346E" }
            GradientStop { position: 1.0; color: "#A01A1E4A" }
        }
        
        Column {
            anchors.centerIn: parent
            spacing: 25
            width: 300

            // Logo
            Image {
                id: logo
                source: "/usr/share/lvetter/logo.jpg"
                anchors.horizontalCenter: parent.horizontalCenter
                width: 110
                height: 110
                fillMode: Image.PreserveAspectFit
            }

            Text {
                text: "Witaj w Lvetter OS"
                color: "white"
                font.pixelSize: 26
                font.bold: true
                font.family: "Inter"
                anchors.horizontalCenter: parent.horizontalCenter
            }

            // Pole użytkownika
            Rectangle {
                width: parent.width
                height: 48
                color: "#30FFFFFF"
                radius: 12
                border.color: "#50FFFFFF"
                border.width: 1
                
                TextInput {
                    id: userField
                    anchors.fill: parent
                    anchors.margins: 15
                    font.pixelSize: 16
                    color: "white"
                    text: userModel.lastUser
                    verticalAlignment: TextInput.AlignVCenter
                }
            }

            // Pole hasła
            Rectangle {
                width: parent.width
                height: 48
                color: "#30FFFFFF"
                radius: 12
                border.color: "#50FFFFFF"
                border.width: 1
                
                TextInput {
                    id: passwordField
                    anchors.fill: parent
                    anchors.margins: 15
                    font.pixelSize: 16
                    color: "white"
                    echoMode: TextInput.Password
                    focus: true
                    verticalAlignment: TextInput.AlignVCenter
                    
                    Keys.onPressed: {
                        if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
                            sddm.login(userField.text, passwordField.text, sessionCombo.index)
                            event.accepted = true
                        }
                    }
                }
            }

            // Przycisk Zaloguj
            Rectangle {
                width: parent.width
                height: 48
                radius: 12
                color: loginMouseArea.pressed ? "#3D398C" : "#5A57CA"
                
                Text {
                    anchors.centerIn: parent
                    text: "Zaloguj"
                    color: "white"
                    font.pixelSize: 16
                    font.bold: true
                    font.family: "Inter"
                }

                MouseArea {
                    id: loginMouseArea
                    anchors.fill: parent
                    onClicked: sddm.login(userField.text, passwordField.text, sessionCombo.index)
                }
            }
        }
    }

    // Zegar
    Clock {
        id: clock
        anchors.top: parent.top
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.margins: 60
        color: "white"
        timeFont.pixelSize: 90
        dateFont.pixelSize: 24
        timeFont.bold: true
    }

    // Dolny pasek z sesją (przeniesione z centrum)
    Row {
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.margins: 25
        spacing: 15

        Text {
            text: "Sesja:"
            color: "white"
            font.pixelSize: 14
            anchors.verticalCenter: parent.verticalCenter
        }
        
        ComboBox {
            id: sessionCombo
            width: 150
            height: 35
            model: sessionModel
            index: sessionModel.lastIndex
        }
    }

    // Przyciski Zasilania
    Row {
        anchors.bottom: parent.bottom
        anchors.right: parent.right
        anchors.margins: 25
        spacing: 15

        Button {
            text: "Uruchom ponownie"
            color: "transparent"
            activeColor: "#4BCCEE"
            font.pixelSize: 14
            onClicked: sddm.reboot()
        }
        Button {
            text: "Wyłącz"
            color: "transparent"
            activeColor: "#4BCCEE"
            font.pixelSize: 14
            onClicked: sddm.powerOff()
        }
    }
}
