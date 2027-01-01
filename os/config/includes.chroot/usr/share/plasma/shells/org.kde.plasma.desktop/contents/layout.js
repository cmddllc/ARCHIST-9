// ARCHIST 9 desktop — Windows 10-inspired taskbar and familiar Start experience.
// KDE Plasma remains the stable desktop/session foundation.
var panel = new Panel
panel.location = "bottom"
panel.height = 48
panel.alignment = "left"
panel.floating = false

// ARCHIST-branded Start button at the far left.
// Use the installed SVG directly. This bypasses icon-theme lookup, which can
// silently fall back to the Debian/KDE default when the theme cache is stale.
var start = panel.addWidget("org.kde.plasma.kickoff")
start.currentConfigGroup = ["General"]
start.writeConfig("icon", "/usr/share/pixmaps/archist-logo.svg")
start.writeConfig("label", "ARCHIST")

// Pinned applications and running-window buttons share one icon task manager.
var tasks = panel.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", "applications:archist-start-menu.desktop,applications:archist-hub.desktop,applications:archist-app-store.desktop,applications:archist-files.desktop,applications:org.kde.dolphin.desktop,applications:firefox-esr.desktop,applications:org.kde.konsole.desktop")
tasks.writeConfig("showOnlyCurrentScreen", "false")
tasks.writeConfig("showOnlyCurrentDesktop", "false")
tasks.writeConfig("groupingStrategy", "1")
tasks.writeConfig("sortingStrategy", "1")
tasks.writeConfig("indicateAudioStreams", "true")

// An expanding spacer keeps status controls grouped at the right edge.
var spacer = panel.addWidget("org.kde.plasma.panelspacer")
spacer.currentConfigGroup = ["General"]
spacer.writeConfig("expanding", "true")

// Native Plasma tray, clock and show-desktop controls.
panel.addWidget("org.kde.plasma.systemtray")
var clock = panel.addWidget("org.kde.plasma.digitalclock")
clock.currentConfigGroup = ["Appearance"]
clock.writeConfig("showDate", "true")
clock.writeConfig("dateFormat", "shortDate")
panel.addWidget("org.kde.plasma.showdesktop")
