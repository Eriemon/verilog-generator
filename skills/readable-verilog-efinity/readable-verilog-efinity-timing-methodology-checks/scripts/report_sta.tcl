# Run inside Efinity STA with the routed project loaded.
set result_dir [file normalize efinity_sta_reports]
if {[file exists $result_dir]} {
    error "Choose a fresh run directory or preserve the previous efinity_sta_reports first."
}
file mkdir $result_dir
puts [format {> INFO: [STA] Timing model: %s} [get_timing_model]]
report_clocks -file [file join $result_dir clocks.rpt]
report_timing_summary -setup -file [file join $result_dir setup.rpt]
report_timing_summary -hold -file [file join $result_dir hold.rpt]
if {[llength [info commands check_timing]]} {
    check_timing
} else {
    puts {> WARNING: [STA] Read constraint diagnostics and endpoint coverage from the implementation reports.}
}
foreach name {clocks setup hold} {
    set report [file join $result_dir $name.rpt]
    if {![file isfile $report] || [file size $report] == 0} {
        error "Missing or empty STA report: $report"
    }
}
puts {> INFO: [STA] Clock, setup and hold reports written. Inspect coverage and slack.}
