"""Offline procedural starter library: editable low-poly assets from parameters."""
from .mesh import Mesh, box, cone, cylinder, uv_sphere

def _part(mesh, scale=(1,1,1), offset=(0,0,0)):
    return mesh.transformed(scale, offset)

def create_asset(kind: str, *, quality: str = "low") -> Mesh:
    """Create a bounded procedural mesh. Coordinates use Y as the up axis."""
    q = {"low": 8, "medium": 12, "high": 20}.get(quality)
    if q is None: raise ValueError("quality must be low, medium, or high")
    k = kind.strip().lower().replace(" ", "_")
    if k in {"cube", "box", "furniture"}: return box()
    if k in {"sphere", "ball", "head"}: return uv_sphere(segments=q, rings=max(5,q//2))
    if k in {"human", "person", "character"}:
        return Mesh.combine([
            _part(box(),(.62,.9,.32),(0,.55,0)),
            _part(uv_sphere(.22,q,max(5,q//2)),(1,1,1),(0,1.22,0)),
            _part(cylinder(.085,.68,q),(1,1,1),(-.42,.48,0)),
            _part(cylinder(.085,.68,q),(1,1,1),(.42,.48,0)),
            _part(cylinder(.12,.78,q),(1,1,1),(-.18,-.28,0)),
            _part(cylinder(.12,.78,q),(1,1,1),(.18,-.28,0)),
        ])
    if k in {"robot", "android"}:
        return Mesh.combine([
            _part(box(),(.72,.82,.48),(0,.55,0)), _part(box(),(.55,.48,.45),(0,1.2,0)),
            _part(uv_sphere(.08,q,max(5,q//2)),(1,1,1),(-.14,1.25,.23)),
            _part(uv_sphere(.08,q,max(5,q//2)),(1,1,1),(.14,1.25,.23)),
            _part(cylinder(.1,.72,q),(1,1,1),(-.48,.5,0)), _part(cylinder(.1,.72,q),(1,1,1),(.48,.5,0)),
            _part(cylinder(.13,.78,q),(1,1,1),(-.2,-.28,0)), _part(cylinder(.13,.78,q),(1,1,1),(.2,-.28,0)),
        ])
    if k in {"animal", "dog", "cat", "quadruped"}:
        return Mesh.combine([
            _part(uv_sphere(.48,q,max(5,q//2)),(1,.72,.65),(0,.45,0)),
            _part(uv_sphere(.3,q,max(5,q//2)),(.85,.85,.85),(0,.72,.55)),
            *[_part(cylinder(.075,.55,q),(1,1,1),(x,.08,z)) for x in (-.28,.28) for z in (-.25,.25)],
            _part(cylinder(.07,.5,q),(1,1,1),(0,.55,-.58)),
        ])
    if k in {"car", "vehicle"}:
        wheels = [_part(cylinder(.22,.14,q),(1,1,1),(x,-.28,z)) for x in (-.62,.62) for z in (-.48,.48)]
        return Mesh.combine([_part(box(),(1.8,.38,1),(0,0,0)),_part(box(),(.95,.48,.82),(0,.38,-.02)),*wheels])
    if k in {"tree", "plant"}:
        return Mesh.combine([_part(cylinder(.13,1,q),(1,1,1),(0,.35,0)),_part(uv_sphere(.65,q,max(5,q//2)),(1,1.15,1),(0,1.05,0))])
    if k in {"house", "building"}:
        return Mesh.combine([_part(box(),(1.6,1.2,1.4),(0,0,0)),_part(cone(.95,.8,q),(1,1,1),(0,1,0))])
    if k in {"cylinder", "pipe"}: return cylinder(segments=q)
    if k == "cone": return cone(segments=q)
    raise ValueError(f"unsupported procedural asset type: {kind}")
