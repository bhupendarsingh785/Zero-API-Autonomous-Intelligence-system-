"""Small, dependency-free procedural mesh core for ASTRA's offline 3D creator."""
from __future__ import annotations
from dataclasses import dataclass
from math import cos, isfinite, pi, sin
from typing import Iterable

Vec3 = tuple[float, float, float]
Face = tuple[int, ...]

@dataclass(frozen=True)
class Mesh:
    vertices: tuple[Vec3, ...]
    faces: tuple[Face, ...]

    def validate(self, max_vertices: int = 250_000) -> None:
        if not self.vertices or not self.faces:
            raise ValueError("mesh must contain vertices and faces")
        if len(self.vertices) > max_vertices:
            raise ValueError(f"mesh exceeds vertex budget ({max_vertices})")
        for vertex in self.vertices:
            if len(vertex) != 3 or not all(isfinite(float(v)) for v in vertex):
                raise ValueError("mesh contains a non-finite or malformed vertex")
        for face in self.faces:
            if len(face) < 3 or len(set(face)) < 3 or any(i < 0 or i >= len(self.vertices) for i in face):
                raise ValueError("mesh contains an invalid face index")

    def transformed(self, scale: Vec3 = (1, 1, 1), offset: Vec3 = (0, 0, 0)) -> "Mesh":
        sx, sy, sz = scale
        ox, oy, oz = offset
        return Mesh(tuple((x*sx+ox, y*sy+oy, z*sz+oz) for x, y, z in self.vertices), self.faces)

    @staticmethod
    def combine(meshes: Iterable["Mesh"]) -> "Mesh":
        vertices, faces = [], []
        for mesh in meshes:
            base = len(vertices)
            vertices.extend(mesh.vertices)
            faces.extend(tuple(i + base for i in face) for face in mesh.faces)
        result = Mesh(tuple(vertices), tuple(faces))
        result.validate()
        return result

def box(width: float = 1, height: float = 1, depth: float = 1) -> Mesh:
    if min(width, height, depth) <= 0:
        raise ValueError("box dimensions must be positive")
    x, y, z = width/2, height/2, depth/2
    return Mesh(((-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)),
                ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def uv_sphere(radius: float = 0.5, segments: int = 12, rings: int = 8) -> Mesh:
    if radius <= 0 or segments < 6 or rings < 3 or segments*rings > 100_000:
        raise ValueError("invalid sphere parameters")
    vertices = []
    for r in range(rings + 1):
        phi = pi * r / rings
        for s in range(segments):
            theta = 2*pi*s/segments
            vertices.append((radius*sin(phi)*cos(theta), radius*cos(phi), radius*sin(phi)*sin(theta)))
    faces = []
    for r in range(rings):
        for s in range(segments):
            a, b = r*segments+s, r*segments+(s+1)%segments
            c, d = (r+1)*segments+(s+1)%segments, (r+1)*segments+s
            if r != 0: faces.append((a,d,b))
            if r != rings-1: faces.append((b,d,c))
    return Mesh(tuple(vertices), tuple(faces))

def cylinder(radius: float = 0.5, height: float = 1, segments: int = 12) -> Mesh:
    if radius <= 0 or height <= 0 or segments < 6 or segments > 4096:
        raise ValueError("invalid cylinder parameters")
    verts = []
    for y in (-height/2, height/2):
        for i in range(segments):
            a = 2*pi*i/segments
            verts.append((radius*cos(a), y, radius*sin(a)))
    bottom, top = len(verts), len(verts)+1
    verts.extend(((0,-height/2,0),(0,height/2,0)))
    faces = []
    for i in range(segments):
        j = (i+1)%segments
        faces.extend(((i,j,segments+j,segments+i),(bottom,j,i),(top,segments+i,segments+j)))
    return Mesh(tuple(verts), tuple(faces))

def cone(radius: float = 0.5, height: float = 1, segments: int = 12) -> Mesh:
    if radius <= 0 or height <= 0 or segments < 6 or segments > 4096:
        raise ValueError("invalid cone parameters")
    verts = [(radius*cos(2*pi*i/segments), -height/2, radius*sin(2*pi*i/segments)) for i in range(segments)]
    verts.append((0,height/2,0)); tip = segments
    verts.append((0,-height/2,0)); center = segments+1
    faces = [(i,(i+1)%segments,tip) for i in range(segments)]
    faces.append(tuple([center] + list(reversed(range(segments)))))
    return Mesh(tuple(verts), tuple(faces))
