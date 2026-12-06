# Pass the project file through the process environment for gw_sh batch execution.
if {![info exists ::env(GOWIN_PROJECT)] || ![file isfile $::env(GOWIN_PROJECT)]} {
    error "Set GOWIN_PROJECT to an existing .gprj file"
}
set stage syn
if {[info exists ::env(GOWIN_REBUILD_STAGE)]} {set stage $::env(GOWIN_REBUILD_STAGE)}
if {$stage ni {syn pnr all}} {error "Choose a build stage: syn, pnr or all"}
open_project [file normalize $::env(GOWIN_PROJECT)]
run $stage
puts [format {> INFO: [Gowin] %s returned; check this run's report and output.} $stage]
