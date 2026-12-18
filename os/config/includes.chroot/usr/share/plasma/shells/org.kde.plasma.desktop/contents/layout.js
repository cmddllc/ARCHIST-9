// ARCHIST desktop: Plasma panel configured with ARCHIST's own launcher and Hub.
var panel = new Panel
panel.location = "bottom"
panel.height = 50
panel.alignment = "left"

var tasks = panel.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", "applications:archist-start-menu.desktop,applications:archist-hub.desktop,applications:org.kde.dolphin.desktop,applications:firefox-esr.desktop,applications:org.kde.konsole.desktop")

panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
panel.addWidget("org.kde.plasma.showdesktop")
