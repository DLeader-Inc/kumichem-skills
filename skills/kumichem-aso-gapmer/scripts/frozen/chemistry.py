"""Extracted chemistry representation helpers, no remote calls."""
import re

_SUGAR_HELM = {
    "DNA": "d",
    "MOE": "moe",
    "CET": "cet",
    "LNA": "lna",
    "2OME": "2ome",
    "RNA": "r",
}

def _aso_chemistry_arrays(
    sequence: str,
    chemistry_template: str | None,
    sugar_mods: list[str] | None,
    backbone_mods: list[str] | None,
) -> tuple[str, list[str], list[str]]:
    seq = re.sub(r"\s+", "", sequence).upper().replace("U", "T")
    if not seq or re.search(r"[^ACGT]", seq):
        raise ValueError("aso_sequence_5_to_3 must contain only A/C/G/T/U")
    templates = {
        "MOE_5_10_5_PS": (20, ["MOE"] * 5 + ["DNA"] * 10 + ["MOE"] * 5),
        "CET_3_10_3_PS": (16, ["CET"] * 3 + ["DNA"] * 10 + ["CET"] * 3),
        "LNA_4_8_4_PS": (16, ["LNA"] * 4 + ["DNA"] * 8 + ["LNA"] * 4),
        "DNA_PS": (None, ["DNA"] * len(seq)),
        "DNA_PO": (None, ["DNA"] * len(seq)),
    }
    if chemistry_template:
        key = chemistry_template.upper()
        gapmer = re.fullmatch(r"(LNA|MOE|CET|2OME|OME)_(\d+)_(\d+)_(\d+)_(PS|PO)", key)
        if gapmer:
            sugar, left, gap, right, linkage = gapmer.groups()
            left, gap, right = int(left), int(gap), int(right)
            if min(left, gap, right) <= 0 or left + gap + right != len(seq):
                raise ValueError(f"{key} requires positive wings/gap summing to sequence length {len(seq)}")
            sugar = '2OME' if sugar == 'OME' else sugar
            return seq, [sugar] * left + ['DNA'] * gap + [sugar] * right, [linkage] * (len(seq) - 1)
        if key not in templates:
            raise ValueError(f"unsupported chemistry_template: {chemistry_template}")
        expected, sugars = templates[key]
        if expected is not None and len(seq) != expected:
            raise ValueError(f"{key} requires length {expected}, got {len(seq)}")
        links = ["PO" if key == "DNA_PO" else "PS"] * (len(seq) - 1)
    else:
        if sugar_mods is None or backbone_mods is None:
            raise ValueError("provide chemistry_template or both sugar_mods and backbone_mods")
        sugars = [str(x).upper().replace("2'-", "2").replace("2′-", "2") for x in sugar_mods]
        links = [str(x).upper() for x in backbone_mods]
        if len(sugars) != len(seq):
            raise ValueError(f"sugar_mods length must equal sequence length {len(seq)}")
        if len(links) != len(seq) - 1:
            raise ValueError(f"backbone_mods length must equal sequence length minus one ({len(seq) - 1})")
    unknown_sugars = sorted(set(sugars) - set(_SUGAR_HELM))
    unknown_links = sorted(set(links) - {"PO", "PS"})
    if unknown_sugars or unknown_links:
        raise ValueError(f"unsupported chemistry: sugars={unknown_sugars}, backbones={unknown_links}")
    return seq, sugars, links

def build_aso_helm(
    aso_sequence_5_to_3: str,
    chemistry_template: str | None = None,
    sugar_mods: list[str] | None = None,
    backbone_mods: list[str] | None = None,
    methylate_c: bool = False,
) -> str:
    """Build deterministic HELM from a base sequence and complete chemistry."""
    seq, sugars, links = _aso_chemistry_arrays(
        aso_sequence_5_to_3, chemistry_template, sugar_mods, backbone_mods,
    )
    units = []
    for index, (base, sugar) in enumerate(zip(seq, sugars, strict=True)):
        base_token = "[m5C]" if methylate_c and base == "C" else base
        sugar_token = _SUGAR_HELM[sugar]
        monomer = f"d({base_token})" if sugar_token == "d" else f"[{sugar_token}]({base_token})"
        if index < len(links):
            monomer += "[sp]" if links[index] == "PS" else "p"
        units.append(monomer)
    return f"RNA1{{{'.'.join(units)}}}$$$$"
