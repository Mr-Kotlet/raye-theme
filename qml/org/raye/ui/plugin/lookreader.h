// The look every Raye app follows: rayeshellrc [Appearance] Look, read
// and followed live (Settings and the first-run window write it with
// KConfig::Notify). Tokens.look comes from here.
//
// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once

#include <KConfigWatcher>
#include <KSharedConfig>
#include <QObject>

class LookReader : public QObject
{
    Q_OBJECT
    // "windows11" or "windows10"
    Q_PROPERTY(QString look READ look NOTIFY lookChanged)

public:
    explicit LookReader(QObject *parent = nullptr);

    QString look() const { return m_look; }
    // the shell's table: windows10, 10 and win10 are Windows 10, anything
    // else is Windows 11
    static QString normalize(const QString &value);

Q_SIGNALS:
    void lookChanged();

private:
    void reload();

    KSharedConfigPtr m_config;
    KConfigWatcher::Ptr m_watcher;
    QString m_look;
};
