# Execute with libero SCRIPT:<this file> from the working project copy.
if {![info exists ::env(LIBERO_PROJECT)] || ![file isfile $::env(LIBERO_PROJECT)]} {
    error "Set LIBERO_PROJECT to an existing .prjx file"
}
set stage PLACEROUTE
if {[info exists ::env(LIBERO_REBUILD_STAGE)]} {set stage $::env(LIBERO_REBUILD_STAGE)}
if {$stage ni {SYNTHESIZE PLACEROUTE VERIFYTIMING}} {error "Choose SYNTHESIZE, PLACEROUTE or VERIFYTIMING"}
open_project -file [file normalize $::env(LIBERO_PROJECT)]
run_tool -name $stage
puts [format {> INFO: [Libero] %s state: %s} $stage [get_tool_state -name $stage]]
close_project -save 1
