"""Read the property tree. A property's name is its path under defs/; a composite's parts are its subdirectories."""
import pathlib, yaml

DEFS = pathlib.Path(__file__).resolve().parent / "defs"

def properties():
    out = {}
    for p in sorted(DEFS.glob("**/property.yaml")):
        d = yaml.safe_load(p.read_text())
        d["name"] = ".".join(p.parent.relative_to(DEFS).parts)
        parts = sorted(".".join(c.parent.relative_to(DEFS).parts) for c in p.parent.glob("*/property.yaml"))
        if parts:
            d["parts"] = parts
        out[d["name"]] = d
    return out

def problems(defs):
    """A property is settled by someone or by its parts, never both and never neither."""
    out = []
    for n, d in defs.items():
        if "by" in d and "parts" in d:
            out.append(f"{n}: has parts and is also settled by {d['by']}")
        if "by" not in d and len(d.get("parts", [])) < 2:
            out.append(f"{n}: is settled by nobody and has fewer than two parts")
    return out
