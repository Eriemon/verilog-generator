# Set td_database, td_package, td_project and td_top in the TD Tcl session.
foreach key {td_database td_package td_project td_top} {
    if {![info exists $key] || [set $key] eq ""} {
        error "Set $key from the target project before elaboration"
    }
}
if {![file isfile $td_project]} {
    error "Project not found: $td_project"
}
import_device $td_database -package $td_package
open_project $td_project
elaborate -top $td_top
puts [format {> INFO: [TD] elaborate returned for %s} $td_top]
