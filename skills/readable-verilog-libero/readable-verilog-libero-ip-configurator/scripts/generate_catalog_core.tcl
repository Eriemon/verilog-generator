# Source in an open target project. Use its installed catalog and exported parameter names.
proc generate_catalog_core {vlnv component parameters} {
    if {$vlnv eq "" || $component eq ""} {error "Supply a catalog VLNV and a new component name"}
    # Libero parameters are a Tcl list of individual NAME:VALUE strings.
    foreach parameter $parameters {
        if {[string first ":" $parameter] <= 0} {error "Expected NAME:VALUE, got $parameter"}
    }
    create_and_configure_core -core_vlnv $vlnv -component_name $component -params $parameters
    generate_component -component_name $component
    puts [format {> INFO: [Libero] Generation command returned for %s. Check component outputs and parent binding.} $component]
}
