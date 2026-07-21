from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET


def _add_mesh_link(
    robot: ET.Element,
    name: str,
    mesh_filename: str,
    material_name: str,
    *,
    origin_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    origin_rpy: tuple[float, float, float] = (0.0, 0.0, 0.0),
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
    collision_mesh_filename: str | None = None,
) -> None:
    link = ET.SubElement(robot, "link", {"name": name})
    origin_attrs = {
        "xyz": " ".join(f"{v:.9g}" for v in origin_xyz),
        "rpy": " ".join(f"{v:.9g}" for v in origin_rpy),
    }
    scale_attr = " ".join(f"{v:.9g}" for v in scale)
    visual = ET.SubElement(link, "visual")
    ET.SubElement(visual, "origin", origin_attrs)
    v_geometry = ET.SubElement(visual, "geometry")
    ET.SubElement(v_geometry, "mesh", {"filename": mesh_filename, "scale": scale_attr})
    ET.SubElement(visual, "material", {"name": material_name})

    collision = ET.SubElement(link, "collision")
    ET.SubElement(collision, "origin", origin_attrs)
    c_geometry = ET.SubElement(collision, "geometry")
    ET.SubElement(c_geometry, "mesh", {"filename": collision_mesh_filename or mesh_filename, "scale": scale_attr})


def export_fixed_joint_urdf(
    *,
    output_path: Path,
    robot_name: str,
    roots_mesh: str,
    trunk_mesh: str,
    joint_name: str = "roots_to_trunk_fixed",
    parent_link: str = "roots",
    child_link: str = "trunk",
    joint_origin_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    joint_origin_rpy: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> Path:
    robot = ET.Element("robot", {"name": robot_name})
    ET.SubElement(robot, "material", {"name": "procedural_roots_brown"})
    ET.SubElement(robot, "material", {"name": "preserved_trunk_brown"})
    _add_mesh_link(robot, parent_link, roots_mesh, "procedural_roots_brown")
    _add_mesh_link(robot, child_link, trunk_mesh, "preserved_trunk_brown")
    joint = ET.SubElement(robot, "joint", {"name": joint_name, "type": "fixed"})
    ET.SubElement(joint, "parent", {"link": parent_link})
    ET.SubElement(joint, "child", {"link": child_link})
    ET.SubElement(
        joint,
        "origin",
        {
            "xyz": " ".join(f"{v:.9g}" for v in joint_origin_xyz),
            "rpy": " ".join(f"{v:.9g}" for v in joint_origin_rpy),
        },
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(robot).write(output_path, encoding="utf-8", xml_declaration=True)
    return output_path


@dataclass
class LinkSpec:
    name: str
    mesh_filename: str
    material_name: str
    color_rgba: tuple[float, float, float, float]
    origin_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0)
    origin_rpy: tuple[float, float, float] = (0.0, 0.0, 0.0)
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)
    collision_mesh_filename: str | None = None


@dataclass
class JointSpec:
    name: str
    parent: str
    child: str
    joint_type: str = "fixed"
    origin_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0)
    origin_rpy: tuple[float, float, float] = (0.0, 0.0, 0.0)


def export_multi_link_fixed_urdf(
    *,
    output_path: Path,
    robot_name: str,
    links: list[LinkSpec],
    joints: list[JointSpec],
) -> Path:
    robot = ET.Element("robot", {"name": robot_name})
    for link in links:
        ET.SubElement(
            robot,
            "material",
            {"name": link.material_name},
        ).append(
            _color_element(link.color_rgba)
        )
    for link in links:
        _add_mesh_link(
            robot,
            link.name,
            link.mesh_filename,
            link.material_name,
            origin_xyz=link.origin_xyz,
            origin_rpy=link.origin_rpy,
            scale=link.scale,
            collision_mesh_filename=link.collision_mesh_filename,
        )
    for joint in joints:
        joint_elem = ET.SubElement(robot, "joint", {"name": joint.name, "type": joint.joint_type})
        ET.SubElement(joint_elem, "parent", {"link": joint.parent})
        ET.SubElement(joint_elem, "child", {"link": joint.child})
        ET.SubElement(
            joint_elem,
            "origin",
            {
                "xyz": " ".join(f"{v:.9g}" for v in joint.origin_xyz),
                "rpy": " ".join(f"{v:.9g}" for v in joint.origin_rpy),
            },
        )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(robot).write(output_path, encoding="utf-8", xml_declaration=True)
    return output_path


def _color_element(rgba: tuple[float, float, float, float]) -> ET.Element:
    return ET.Element("color", {"rgba": " ".join(f"{v:.6g}" for v in rgba)})
