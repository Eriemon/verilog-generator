# Apply the single requested initialization change in an open project.
foreach key {rom_instance rom_init} {
    if {![info exists $key] || [set $key] eq ""} {
        error "Set $key in the open project's Tcl console"
    }
}
if {![file isfile $rom_init]} {
    error "Initialization file not found: $rom_init"
}
set target_rom [get_ips $rom_instance]
if {[llength $target_rom] != 1} {
    error "Expected one ROM instance: $rom_instance"
}
report_property $target_rom
set_property CONFIG.Memory_Initialization_File [file normalize $rom_init] $target_rom
report_property $target_rom
generate_target $target_rom
