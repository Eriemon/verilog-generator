# Load in the Fabric Debugger Tcl Console; no ProbeOut write is issued.
proc read_dvio {device_index core_index} {
    if {![string is integer -strict $device_index] || $device_index < 0 ||
        ![string is integer -strict $core_index] || $core_index < 0} {
        error "Supply nonnegative device and DVIO indices from the connected session"
    }
    dbg_select_current_dvio -device $device_index -dvio $core_index
    dbg_show_current_dvio
    dbg_dvio_refresh_input
    dbg_dvio_refresh_output
    dbg_dvio_print
}
