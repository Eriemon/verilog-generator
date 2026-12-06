# Run with vsim -c -do simulate.do from a fresh writable example directory.
onerror {quit -code 1}
vlib work
vmap work work
vlog -sv registered_rom.v tb_registered_rom.sv
vsim work.tb_registered_rom
onfinish exit
run -all
quit -code 0
