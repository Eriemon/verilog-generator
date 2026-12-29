"""按明确协议及别名选取随技能安装的接口合同参考。"""
from pathlib import Path
import re


def key(name):
    return re.sub(r"[\s_-]+", "", name.casefold().replace("²", "2"))


def port_prefix(protocol):
    """项目端口的协议标记；相同信号体系的版本共用标记。"""
    name = protocol.lower()
    if name == "usb3.0":
        return "usb3"
    if name.startswith("caui-"):
        return "caui"
    if name in ("j-link", "d-phy", "c-phy", "csi-2"):
        return name.replace("-", "")
    if name == "1-wire":
        return "onewire"
    if name.startswith("tl-"):
        return "tilelink"
    if name.startswith("aurora-"):
        return "aurora"
    if name in ("sfp+", "sfp28"):
        return "sfp"
    if name == "displayport":
        return "dp"
    if name == "v-by-one-hs":
        return "vbyone"
    if name.endswith("-sdi"):
        return "sdi"
    if name.startswith("qsfp"):
        return "qsfp"
    if name == "canopen":
        return "canopen"
    if name.endswith(("-adc", "-dac")):
        return name.split("-")[-1]
    if name == "iq-stream":
        return "iq"
    if "stream" in name and name.startswith("axi"):
        return "axis"
    for family in ("axi", "ace"):
        if name.startswith(family):
            return family + "_lite" if name.endswith("-lite") else family
    for family in ("apb", "ahb", "rgmii", "can"):
        if name.startswith(family):
            return family
    if name in ("q-channel", "p-channel"):
        return "lpi"
    if name == "wishbone":
        return "wb"
    return name.replace("-", "" if name.startswith("rs-") else "_")


def profiles(requested, *, context=""):
    index, choices = {}, []
    module = Path(__file__).resolve()
    skill = module.parents[2]
    references = skill / "references" if (skill / "SKILL.md").is_file() else module.with_name("references")
    directory = references / "profiles"
    if not directory.is_dir():
        raise FileNotFoundError(f"找不到总线接口参考目录: {directory}")
    mentions = []
    for path in sorted(directory.glob("*.md")):
        body = path.read_text(encoding="utf-8")
        parts = re.split(r"^## (.+)$", body, flags=re.M)
        for heading, content in zip(parts[1::2], parts[2::2]):
            for variant in heading.split("; "):
                names = variant.split(" | ")
                detail = path.with_suffix("") / (names[0].lower() + ".md")
                entry = {"protocol": names[0], "family": path.stem, "guidance": content.partition("\n详细设计：")[0].strip(),
                         "port_prefix": port_prefix(names[0]), "reference": str(detail),
                         "family_reference": str(path), "sources": parts[0].strip()}
                choices.append(names[0])
                for name in names:
                    if context and not requested:
                        variant = r"[\s_-]*".join(map(re.escape, re.split(r"[\s_-]+", name)))
                        pattern = r"(?<![A-Za-z0-9])" + variant + r"(?![A-Za-z0-9])"
                        flags = 0 if name.upper() == "CAN" else re.I | re.ASCII
                        for match in re.finditer(pattern, context, flags):
                            mentions.append((match.start(), match.end(), names[0]))
                    if key(name) in index and index[key(name)] is not entry:
                        raise ValueError(f"重复协议别名: {name}")
                    index[key(name)] = entry
    matched, unknown = {}, []
    # Suppress embedded family names only within that occurrence, preserving explicit bridge endpoints.
    selected = []
    end = 0
    for start, stop, name in sorted(mentions, key=lambda m: (m[0], -m[1])):
        if start >= end:
            selected.append(name)
            end = stop
    for name in requested or dict.fromkeys(selected):
        item = index.get(key(name))
        if item:
            if item["protocol"] not in matched:
                matched[item["protocol"]] = {**item, "detail": Path(item["reference"]).read_text(encoding="utf-8")}
        else:
            unknown.append(name)
    return {"passed": not unknown, "profiles": list(matched.values()), "needs_specification": unknown,
            "available": choices if not requested or unknown else []}


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["bus", *sys.argv[1:]]))
