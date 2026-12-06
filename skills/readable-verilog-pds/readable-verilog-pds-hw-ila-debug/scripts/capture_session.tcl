# Load inside an already connected PDS Fabric Debugger Tcl Console.
proc capture_identity {} {
    dbg_get_cur_core
    dbg_get_buses
    dbg_list -data_port 1 -trig_port 1
}
proc capture_arm {} {
    dbg_run
}
proc capture_immediate {} {
    dbg_trig_immd
}
proc capture_stop {} {
    dbg_stop
}
