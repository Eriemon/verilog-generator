# Pass the project file through the process environment for gw_sh batch execution.
if {![info exists ::env(GOWIN_PROJECT)] || ![file isfile $::env(GOWIN_PROJECT)]} {
    error "Set GOWIN_PROJECT to an existing .gprj file"
}
open_project [file normalize $::env(GOWIN_PROJECT)]
run syn
puts {> INFO: [Gowin] Synthesis command returned; check the current synthesis report.}
