# Run from the project copy with diamondc.
foreach key {EDA_PROJECT EDA_IMPL} {
    if {![info exists ::env($key)] || $::env($key) eq ""} {
        error "Set $key to the value from the project"
    }
}
set project [file normalize $::env(EDA_PROJECT)]
if {![file isfile $project] || ![string equal -nocase [file extension $project] .ldf]} {
    error "Expected an existing .ldf project: $project"
}
prj_project open $project
prj_run Synthesis -impl $::env(EDA_IMPL)
prj_project close
puts {> INFO: [diamond] Synthesis command returned. Inspect the implementation log.}
