# Execute with libero SCRIPT:<this file> from the working project copy.
if {![info exists ::env(LIBERO_PROJECT)] || ![file isfile $::env(LIBERO_PROJECT)]} {
    error "Set LIBERO_PROJECT to an existing .prjx file"
}
open_project -file [file normalize $::env(LIBERO_PROJECT)]
run_tool -name VERIFYTIMING
puts [format {> INFO: [Libero] VERIFYTIMING state: %s} [get_tool_state -name VERIFYTIMING]]
close_project -save 1
