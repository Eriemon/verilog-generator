set_arch -family Logos -device PGL100H -package FBG900 -speedgrade -6
add_design {rtl/top.v}
add_constraint {constraints/top.fdc}
compile -top_module top
synthesize -ads -selected_syn_tool_opt 2
