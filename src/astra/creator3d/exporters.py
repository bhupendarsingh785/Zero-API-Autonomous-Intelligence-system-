"""Dependency-free OBJ and binary glTF (GLB 2.0) exporters."""
from __future__ import annotations
import json, math, struct
from pathlib import Path
from .mesh import Mesh

def export_obj(mesh: Mesh, path: str | Path) -> Path:
    mesh.validate(); path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("# ASTRA Universal 3D Creator - Wavefront OBJ\n")
        for x,y,z in mesh.vertices: f.write(f"v {x:.7g} {y:.7g} {z:.7g}\n")
        for face in mesh.faces: f.write("f " + " ".join(str(i+1) for i in face) + "\n")
    return path

def _normal(a,b,c):
    ux,uy,uz=(b[i]-a[i] for i in range(3)); vx,vy,vz=(c[i]-a[i] for i in range(3))
    nx,ny,nz=uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
    length=math.sqrt(nx*nx+ny*ny+nz*nz) or 1.0
    return nx/length,ny/length,nz/length

def export_glb(mesh: Mesh, path: str | Path) -> Path:
    mesh.validate()
    positions=list(mesh.vertices); normals=[[0.0,0.0,0.0] for _ in positions]; indices=[]
    for face in mesh.faces:
        for j in range(1,len(face)-1):
            tri=(face[0],face[j],face[j+1]); indices.extend(tri)
            n=_normal(*(positions[i] for i in tri))
            for i in tri:
                for axis in range(3): normals[i][axis]+=n[axis]
    for n in normals:
        length=math.sqrt(sum(v*v for v in n)) or 1.0
        for i in range(3): n[i]/=length
    pos_bytes=b"".join(struct.pack("<3f",*v) for v in positions)
    norm_bytes=b"".join(struct.pack("<3f",*v) for v in normals)
    use_u32=len(positions)>65535
    index_bytes=b"".join(struct.pack("<I" if use_u32 else "<H",i) for i in indices)
    def pad(data): return data + b"\0"*((4-len(data)%4)%4)
    pos_off=0; norm_off=len(pad(pos_bytes)); idx_off=norm_off+len(pad(norm_bytes))
    binary=pad(pos_bytes)+pad(norm_bytes)+pad(index_bytes)
    mins=[min(v[i] for v in positions) for i in range(3)]; maxs=[max(v[i] for v in positions) for i in range(3)]
    component=5125 if use_u32 else 5123
    gltf={"asset":{"version":"2.0","generator":"ASTRA Universal 3D Creator"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],
      "meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1},"indices":2,"material":0}]}],
      "materials":[{"pbrMetallicRoughness":{"baseColorFactor":[0.72,0.78,0.9,1.0],"metallicFactor":0.0,"roughnessFactor":0.82},"doubleSided":True}],
      "buffers":[{"byteLength":len(binary)}],"bufferViews":[
       {"buffer":0,"byteOffset":pos_off,"byteLength":len(pos_bytes),"target":34962},
       {"buffer":0,"byteOffset":norm_off,"byteLength":len(norm_bytes),"target":34962},
       {"buffer":0,"byteOffset":idx_off,"byteLength":len(index_bytes),"target":34963}],
      "accessors":[{"bufferView":0,"componentType":5126,"count":len(positions),"type":"VEC3","min":mins,"max":maxs},
       {"bufferView":1,"componentType":5126,"count":len(normals),"type":"VEC3"},
       {"bufferView":2,"componentType":component,"count":len(indices),"type":"SCALAR","min":[min(indices)],"max":[max(indices)]}]}
    json_bytes=json.dumps(gltf,separators=(",",":"),ensure_ascii=True).encode("utf-8")
    json_bytes+=b" "*((4-len(json_bytes)%4)%4)
    total=12+8+len(json_bytes)+8+len(binary)
    glb=struct.pack("<4sII",b"glTF",2,total)+struct.pack("<I4s",len(json_bytes),b"JSON")+json_bytes+struct.pack("<I4s",len(binary),b"BIN\0")+binary
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(glb)
    return path
