# Source this file without starting a scan. Select the target lane in Fabric Debugger first.
proc hsst_read_status {} {
    dbg_hsst_update
}
proc hsst_start_scan {scan_id} {
    if {![string is integer -strict $scan_id] || $scan_id < 0} {error "Invalid scan index"}
    dbg_hsst_start -scan $scan_id
}
proc hsst_stop_scan {} {
    dbg_hsst_stop
}
