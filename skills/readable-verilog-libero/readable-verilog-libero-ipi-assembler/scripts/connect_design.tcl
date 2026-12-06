# Load in an open Libero project. Pass pin names exactly as reported by SmartDesign.
proc connect_design_pins {design source sink} {
    if {$design eq "" || $source eq "" || $sink eq "" || $source eq $sink} {
        error "Provide the SmartDesign name, source pin and distinct sink pin"
    }
    sd_connect_pins -sd_name $design -pin_names [list $source $sink]
}
proc generate_connected_design {design} {
    if {$design eq ""} {error "Missing SmartDesign name"}
    generate_component -component_name $design
}
