// Stand-in for the notification list of the Action Center (Windows 10
// look): a plain list model with the roles the panel reads.
import QtQuick

ListModel {
    enum Role { DisplayRole = 0 }
    enum Type { NotificationType = 1, JobType = 2 }
    enum ClearFlag { ClearHistory = 1, ClearExpired = 2 }
    enum GroupMode { GroupDisabled = 0, GroupApplicationsFlat = 1 }
    enum SortMode { SortByDate = 0, SortByTypeAndUrgency = 1 }
    enum Urgency { LowUrgency = 1, NormalUrgency = 2, CriticalUrgency = 4 }
    property bool showExpired: true
    property bool showDismissed: true
    property bool showJobs: false
    property int groupMode: 0
    property int sortMode: 0
    property int urgencies: 7
    property int cleared: 0
    function clear(flags) { cleared++; remove(0, count) }
}
