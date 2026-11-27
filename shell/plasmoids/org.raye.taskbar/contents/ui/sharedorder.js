// SPDX-License-Identifier: GPL-3.0-or-later
// The order of the apps that are not pinned, one for the taskbars of every
// screen: they all run in the same Plasma, so an app keeps its place from
// one screen to the next and a drag on one screen moves it on all of them.
.pragma library

var MAX = 300
var order = []
var listeners = []

// the shared order, adding the keys it does not know yet in the order given
function learn(keys) {
    var grew = false
    for (var i = 0; i < keys.length; ++i) {
        if (keys[i] !== "" && order.indexOf(keys[i]) < 0) {
            order.push(keys[i])
            grew = true
        }
    }
    if (order.length > MAX)
        order = order.slice(order.length - MAX)
    return order
}

// a drag put these apps in this order: they go first, the rest after
function reorder(keys) {
    var next = []
    for (var i = 0; i < keys.length; ++i) {
        if (keys[i] !== "" && next.indexOf(keys[i]) < 0)
            next.push(keys[i])
    }
    for (var j = 0; j < order.length; ++j) {
        if (next.indexOf(order[j]) < 0)
            next.push(order[j])
    }
    order = next
    var all = listeners.slice()
    for (var k = 0; k < all.length; ++k) {
        try { all[k]() } catch (e) { }
    }
}

function subscribe(f) {
    if (listeners.indexOf(f) < 0)
        listeners.push(f)
}

function unsubscribe(f) {
    var i = listeners.indexOf(f)
    if (i >= 0)
        listeners.splice(i, 1)
}
