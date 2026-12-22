// Loads the optional security-question service (SignInRecovery, from
// raye-settings) for "I forgot my PIN / password".
//
// The module may be missing, fail to load, or not answer: backend is then
// null, and SignInColumn shows no link. Nothing here can stop signing in.
//
// In:  active   false loads nothing
//      source   the file that makes the service (tests point it elsewhere)
// Out: backend  the SignInRecovery, or null
//      status   the Loader's status
import QtQuick

Item {
    id: service

    property bool active: true
    property url source: Qt.resolvedUrl("RecoveryBackend.qml")

    readonly property QtObject backend: loader.status === Loader.Ready && loader.item ? loader.item : null
    readonly property int status: loader.status

    visible: false
    width: 0
    height: 0

    Loader {
        id: loader
        active: service.active
        source: service.active ? service.source : ""
    }
}
