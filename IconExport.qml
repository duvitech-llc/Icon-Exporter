// IconExport.qml
import QtQuick 6.5
import QtQuick.Window 6.5

Window {
    id: win
    visible: true      // can be true; we grab offscreen anyway
    color: "transparent"
    width: 256; height: 256
    title: "Icon Exporter"

    // Load your icon fonts (adjust paths to your real files)
    // Example: Font Awesome for \uf080, Material Symbols for \uebxx, \ueaxx
    FontLoader { id: fa;        source: "fonts/fa-solid-900.ttf" }         // Font Awesome 6 Free Solid
    FontLoader { id: material;  source: "fonts/MaterialIcons-Regular.ttf" } // or MaterialSymbols*.ttf

    // List your icons here with the font they belong to
    // name -> filename stem, glyph -> unicode, family -> "fa" or "material"
    property var icons: [
        { name: "demo",     glyph: "\ueb34", family: "material", color: "#2C3E50" },
        { name: "analyze",  glyph: "\uf080", family: "fa",       color: "#2C3E50" },
        { name: "settings", glyph: "\ueabf", family: "material", color: "#2C3E50" }
    ]

    // Export sizes you want
    property var sizes: [32, 64, 128, 256]

    // The glyph being rendered
    Rectangle {
        id: canvas
        anchors.fill: parent
        color: "transparent"

        Text {
            id: glyph
            anchors.centerIn: parent
            text: exporter.indexIcon >= 0 ? icons[exporter.indexIcon].glyph : ""
            color: exporter.indexIcon >= 0 ? icons[exporter.indexIcon].color : "black"
            font.family: {
                if (exporter.indexIcon < 0) return ""
                const fam = icons[exporter.indexIcon].family
                return fam === "fa" ? fa.name : material.name
            }
            font.pixelSize: exporter.currentSize
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            renderType: Text.NativeRendering
        }
    }

    // Export controller
    QtObject {
        id: exporter
        property int indexIcon: -1
        property int indexSize: -1
        property int currentSize: 128

        function next() {
            // advance size first
            indexSize++
            if (indexSize >= sizes.length) {
                indexSize = 0
                indexIcon++
            }
            if (indexIcon >= icons.length) {
                Qt.quit()
                return
            }

            currentSize = sizes[indexSize]
            // set window to tight square around glyph, plus padding
            const pad = Math.ceil(currentSize * 0.25)
            win.width = currentSize + pad * 2
            win.height = currentSize + pad * 2

            // allow one frame to render before grabbing
            Qt.callLater(exportOne)
        }

        function exportOne() {
            const icon = icons[indexIcon]
            const filename = `export/${icon.name}_${currentSize}.png`
            // Grab the whole window (transparent bg preserved)
            win.contentItem.grabToImage(function(result) {
                result.saveToFile(filename)
                next()
            }, Qt.size(win.width, win.height))
        }
    }

    Component.onCompleted: exporter.next()
}
