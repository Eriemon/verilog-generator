"""兼容原规格入口，实际实现随 spec 子技能安装。"""
from verilog_generator.specs.specification import identifier, load_spec, write_specs

if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["write-spec", *sys.argv[1:]]))
