// ARCHIST Windows-inspired desktop panel layout for new Plasma users.
var panel = new Panel
panel.location = "bottom"
panel.height = 46
panel.alignment = "center"
panel.addWidget("org.kde.plasma.kickoff")
panel.addWidget("org.kde.plasma.pager")
panel.addWidget("org.kde.plasma.icontasks")
panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
panel.addWidget("org.kde.plasma.showdesktop")
