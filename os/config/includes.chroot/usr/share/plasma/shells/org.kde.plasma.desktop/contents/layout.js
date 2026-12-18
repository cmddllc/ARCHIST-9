// ARCHIST Windows-inspired desktop: a full-width bottom taskbar with ARCHIST Start first.
var panel = new Panel
panel.location = "bottom"
panel.height = 48
panel.alignment = "left"

// The ARCHIST Start launcher is the first pinned taskbar item.
// The standalone ARCHIST Start application supplies the searchable Start experience.
var tasks = panel.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", "applications:archist-start-menu.desktop,applications:org.kde.dolphin.desktop,applications:firefox-esr.desktop,applications:org.kde.konsole.desktop")

// Keep familiar desktop status and productivity controls on the right side.
panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
panel.addWidget("org.kde.plasma.showdesktop")
