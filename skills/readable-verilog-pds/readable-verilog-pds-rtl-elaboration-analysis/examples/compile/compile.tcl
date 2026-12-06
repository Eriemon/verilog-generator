set_arch -family Logos -device PGL100H -package FBG900 -speedgrade -6
add_design {top.v}
compile -top_module top
