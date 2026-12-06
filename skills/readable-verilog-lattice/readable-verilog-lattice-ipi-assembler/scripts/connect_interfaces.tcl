# Run in an open Propel Builder system with components already instantiated.
proc connect_interfaces {master slave} {
    if {$master eq "" || $slave eq "" || $master eq $slave} {error "Select two distinct interface endpoints"}
    sbp_connect_interface_net $master $slave
}
