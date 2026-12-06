# Source in an open Gowin project. Obtain the names and values from its IP catalog.
proc configure_instance {instance changes} {
    set objects [get_ips $instance]
    if {[llength $objects] != 1} {error "Expected one IP matching $instance"}
    if {![dict size $changes]} {error "Supply at least one requested property"}
    set available [list_property $objects]
    dict for {name value} $changes {
        if {[lsearch -exact $available $name] < 0} {error "Property is absent from $instance: $name"}
    }
    report_property $objects
    dict for {name value} $changes {
        set_property $name $value $objects
    }
    report_property $objects
    generate_target $objects
    puts [format {> INFO: [Gowin] Generation command returned for %s; verify saved properties and generated files.} $instance]
}
