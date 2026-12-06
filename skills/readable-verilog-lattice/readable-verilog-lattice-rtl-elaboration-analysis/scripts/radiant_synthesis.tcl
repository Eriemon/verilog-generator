# Run from the project copy with radiantc.
foreach key {EDA_PROJECT EDA_IMPL} {
    if {![info exists ::env($key)] || $::env($key) eq ""} {
        error "Set $key to the value from the project"
    }
}
set project [file normalize $::env(EDA_PROJECT)]
if {![file isfile $project] || ![string equal -nocase [file extension $project] .rdf]} {
    error "Expected an existing .rdf project: $project"
}
prj_open $project
prj_run Synthesis -impl $::env(EDA_IMPL)
prj_close
puts {> INFO: [radiant] Synthesis command returned. Inspect the implementation log.}
