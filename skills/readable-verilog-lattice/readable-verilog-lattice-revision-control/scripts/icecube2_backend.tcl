# Replay the back end in a clean build copy containing the synthesized EDIF.
if {$argc != 4} {
    error "Usage: tclsh icecube2_backend.tcl device-package top edif-stem tool-options"
}
set device [lindex $argv 0]
set top [lindex $argv 1]
set edif [lindex $argv 2]
set options [lindex $argv 3]
if {![file isfile "${edif}.edf"]} {
    error "Missing input EDIF: ${edif}.edf"
}
if {![info exists ::env(SBT_DIR)]} {
    error "Set SBT_DIR from the iCEcube2 back-end environment"
}
set library [file join $::env(SBT_DIR) tcl sbt_backend_synpl.tcl]
if {![file isfile $library]} {
    error "Cannot find the vendor Tcl library: $library"
}
source $library
run_sbt_backend_auto $device $top [pwd] [pwd] $options $edif
puts {> INFO: [iCEcube2] Back-end call returned. Check the router report and bitmap output.}
