import json, struct
import pytest
from astra.creator3d import Mesh, box, cylinder, uv_sphere, create_asset, export_glb, export_obj

@pytest.mark.parametrize("kind",["cube","sphere","human","robot","animal","car","tree","house","cylinder","cone"])
def test_generators_make_valid_meshes(kind):
    mesh=create_asset(kind,quality="low"); mesh.validate()
    assert mesh.vertices and mesh.faces

def test_bad_quality_and_kind_rejected():
    with pytest.raises(ValueError): create_asset("human",quality="ultra")
    with pytest.raises(ValueError): create_asset("spaceship")

def test_mesh_rejects_invalid_indices():
    with pytest.raises(ValueError): Mesh(((0,0,0),),((0,1,2),)).validate()

def test_mesh_rejects_non_finite_vertices():
    with pytest.raises(ValueError): Mesh(((float("nan"),0,0),),((0,0,0),)).validate()

def test_primitives_reject_unbounded_parameters():
    with pytest.raises(ValueError): uv_sphere(segments=1000000)
    with pytest.raises(ValueError): cylinder(segments=3)

def test_obj_export(tmp_path):
    data=export_obj(box(),tmp_path/"box.obj").read_text()
    assert "v " in data and "f " in data

def test_glb_header_and_json_chunk(tmp_path):
    data=export_glb(create_asset("human"),tmp_path/"human.glb").read_bytes()
    magic,version,total=struct.unpack("<4sII",data[:12])
    assert (magic,version,total)==(b"glTF",2,len(data))
    length,kind=struct.unpack("<I4s",data[12:20])
    assert kind==b"JSON"
    doc=json.loads(data[20:20+length].decode("utf-8"))
    assert doc["asset"]["version"]=="2.0"
    assert len(doc["accessors"])==3
