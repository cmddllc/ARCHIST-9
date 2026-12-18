// ARCHIST Plasma desktop layout: branded launcher, pinned apps and native quick settings.
var panel = new Panel
panel.location = "bottom"
panel.height = 46
panel.alignment = "center"

var kickoff = panel.addWidget("org.kde.plasma.kickoff")
panel.addWidget("org.kde.plasma.pager")
var tasks = panel.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", "applications:archist-start-menu.desktop,applications:org.kde.dolphin.desktop,applications:firefox-esr.desktop,applications:org.kde.konsole.desktop")

panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
panel.addWidget("org.kde.plasma.showdesktop")
