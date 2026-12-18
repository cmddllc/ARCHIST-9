// ARCHIST 9 desktop — Windows 10-inspired taskbar and familiar Start experience.
// KDE Plasma remains the stable desktop/session foundation.
var panel = new Panel
panel.location = "bottom"
panel.height = 44
panel.alignment = "left"
panel.floating = false

// ARCHIST-branded Start button at the far left.
var start = panel.addWidget("org.kde.plasma.kickoff")
start.currentConfigGroup = ["General"]
start.writeConfig("icon", "archist-logo")
start.writeConfig("label", "ARCHIST")

// Familiar left-aligned pinned apps and running-window buttons.
var tasks = panel.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", "applications:archist-start-menu.desktop,applications:archist-hub.desktop,applications:archist-app-store.desktop,applications:archist-files.desktop,applications:org.kde.dolphin.desktop,applications:firefox-esr.desktop,applications:org.kde.konsole.desktop")
tasks.writeConfig("showOnlyCurrentScreen", "false")
tasks.writeConfig("showOnlyCurrentDesktop", "false")

// System tray, clock and show-desktop remain grouped on the right.
panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
panel.addWidget("org.kde.plasma.showdesktop")
