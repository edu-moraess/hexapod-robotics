#!/usr/bin/env python3
"""Compose validated CAD manifest frames into assembly- and body-relative poses.

Transforms use column vectors and the convention:
    parent_point = parent_T_child @ child_point

Translations are normalized to metres and Euler angles to radians. The body
frame is the reference for body-relative outputs; its assembly-relative pose is
preserved separately. This module evaluates metadata only and does not import
or inspect CAD solids.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Sequence

from cad_manifest import ManifestError, validate_manifest


REPORT_SCHEMA = "cad_frame_transform_report/1.0"


def _mat3_multiply(a: Sequence[Sequence[float]],
                   b: Sequence[Sequence[float]]) -> tuple[tuple[float, ...], ...]:
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3))
        for i in range(3)
    )


def _mat3_vector(a: Sequence[Sequence[float]],
                 v: Sequence[float]) -> tuple[float, float, float]:
    return tuple(sum(a[i][j] * v[j] for j in range(3)) for i in range(3))


def _transpose3(a: Sequence[Sequence[float]]) -> tuple[tuple[float, ...], ...]:
    return tuple(tuple(a[j][i] for j in range(3)) for i in range(3))


def _rotation_x(angle: float) -> tuple[tuple[float, ...], ...]:
    c, s = math.cos(angle), math.sin(angle)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def _rotation_y(angle: float) -> tuple[tuple[float, ...], ...]:
    c, s = math.cos(angle), math.sin(angle)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def _rotation_z(angle: float) -> tuple[tuple[float, ...], ...]:
    c, s = math.cos(angle), math.sin(angle)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def rotation_from_xyz(
    angles_xyz_rad: Sequence[float],
    convention: str,
) -> tuple[tuple[float, ...], ...]:
    """Build an active rotation matrix for column vectors.

    intrinsic_xyz means rotations about moving x, then y', then z'' axes:
    R = Rx(x) @ Ry(y) @ Rz(z).

    extrinsic_xyz means rotations about fixed x, then y, then z axes:
    R = Rz(z) @ Ry(y) @ Rx(x).
    """
    if len(angles_xyz_rad) != 3:
        raise ManifestError("rotation_xyz must contain exactly three angles.")
    angles = tuple(float(value) for value in angles_xyz_rad)
    if not all(math.isfinite(value) for value in angles):
        raise ManifestError("rotation_xyz angles must be finite.")
    rx = _rotation_x(angles[0])
    ry = _rotation_y(angles[1])
    rz = _rotation_z(angles[2])
    if convention == "intrinsic_xyz":
        return _mat3_multiply(_mat3_multiply(rx, ry), rz)
    if convention == "extrinsic_xyz":
        return _mat3_multiply(_mat3_multiply(rz, ry), rx)
    raise ManifestError(
        "rotation convention must be 'intrinsic_xyz' or 'extrinsic_xyz'."
    )


def _compose4(
    parent_t_child: Sequence[Sequence[float]],
    child_t_descendant: Sequence[Sequence[float]],
) -> tuple[tuple[float, ...], ...]:
    return tuple(
        tuple(
            sum(parent_t_child[i][k] * child_t_descendant[k][j]
                for k in range(4))
            for j in range(4)
        )
        for i in range(4)
    )


def _rigid_transform(
    rotation: Sequence[Sequence[float]],
    translation_m: Sequence[float],
) -> tuple[tuple[float, ...], ...]:
    return (
        (rotation[0][0], rotation[0][1], rotation[0][2], translation_m[0]),
        (rotation[1][0], rotation[1][1], rotation[1][2], translation_m[1]),
        (rotation[2][0], rotation[2][1], rotation[2][2], translation_m[2]),
        (0.0, 0.0, 0.0, 1.0),
    )


def _inverse_rigid(
    transform: Sequence[Sequence[float]],
) -> tuple[tuple[float, ...], ...]:
    rotation = tuple(tuple(transform[i][j] for j in range(3)) for i in range(3))
    inverse_rotation = _transpose3(rotation)
    translation = tuple(transform[i][3] for i in range(3))
    inverse_translation = tuple(
        -value for value in _mat3_vector(inverse_rotation, translation)
    )
    return _rigid_transform(inverse_rotation, inverse_translation)


def transform_point(
    transform: Sequence[Sequence[float]],
    point_xyz: Sequence[float],
) -> tuple[float, float, float]:
    """Map a point from the transform's child frame into its parent frame."""
    if len(point_xyz) != 3:
        raise ManifestError("Point must contain exactly three coordinates.")
    point = tuple(float(value) for value in point_xyz)
    if not all(math.isfinite(value) for value in point):
        raise ManifestError("Point coordinates must be finite.")
    rotation = tuple(tuple(transform[i][j] for j in range(3)) for i in range(3))
    rotated = _mat3_vector(rotation, point)
    return tuple(rotated[i] + float(transform[i][3]) for i in range(3))


def evaluate_frame_transforms(manifest: dict[str, Any]) -> dict[str, Any]:
    """Validate a manifest and return deterministic composed frame transforms.

    Each frame's translation and rotation are relative to its declared parent.
    The root body frame may have a non-identity pose in the implicit assembly
    reference frame. Both assembly_T_frame and body_T_frame are returned.
    """
    validation = validate_manifest(manifest)
    assembly = manifest["assembly"]
    length_scale = 1e-3 if assembly["units"]["length"] == "mm" else 1.0
    angle_scale = math.pi / 180.0 if assembly["units"]["angle"] == "deg" else 1.0
    convention = assembly["rotation_convention"]

    frame_map = {frame["id"]: frame for frame in manifest["frames"]}
    body_ids = [frame_id for frame_id, frame in frame_map.items()
                if frame["kind"] == "body"]
    if len(body_ids) != 1:
        # validate_manifest already enforces this; retain a local defensive gate.
        raise ManifestError("Exactly one root body frame is required.")
    body_id = body_ids[0]

    local_transforms = {}
    for frame_id, frame in frame_map.items():
        translation = tuple(float(value) * length_scale
                            for value in frame["translation"])
        angles = tuple(float(value) * angle_scale
                       for value in frame["rotation_xyz"])
        rotation = rotation_from_xyz(angles, convention)
        local_transforms[frame_id] = _rigid_transform(rotation, translation)

    assembly_transforms: dict[str, tuple[tuple[float, ...], ...]] = {}

    def resolve(frame_id: str) -> tuple[tuple[float, ...], ...]:
        if frame_id in assembly_transforms:
            return assembly_transforms[frame_id]
        parent_id = frame_map[frame_id]["parent"]
        if parent_id is None:
            result = local_transforms[frame_id]
        else:
            result = _compose4(resolve(parent_id), local_transforms[frame_id])
        assembly_transforms[frame_id] = result
        return result

    for frame_id in frame_map:
        resolve(frame_id)

    assembly_t_body = assembly_transforms[body_id]
    body_t_assembly = _inverse_rigid(assembly_t_body)
    frame_results = {}
    for frame_id, frame in frame_map.items():
        assembly_t_frame = assembly_transforms[frame_id]
        body_t_frame = _compose4(body_t_assembly, assembly_t_frame)
        frame_results[frame_id] = {
            "kind": frame["kind"],
            "parent": frame["parent"],
            "leg": frame.get("leg"),
            "joint": frame.get("joint"),
            "assembly_T_frame_m": [list(row) for row in assembly_t_frame],
            "body_T_frame_m": [list(row) for row in body_t_frame],
            "origin_body_xyz_m": [body_t_frame[i][3] for i in range(3)],
            "rotation_body_matrix": [
                list(body_t_frame[i][j] for j in range(3)) for i in range(3)
            ],
        }

    return {
        "schema": REPORT_SCHEMA,
        "valid": True,
        "assembly_id": validation["assembly_id"],
        "revision": validation["revision"],
        "rotation_convention": convention,
        "input_units": dict(assembly["units"]),
        "output_units": {"length": "m", "angle": "rad"},
        "body_frame_id": body_id,
        "frame_count": len(frame_results),
        "frames": frame_results,
        "limitations": [
            "Transforms are derived from manifest metadata; CAD geometry is not imported.",
            "The implicit assembly reference frame is not tied to a world, ground, or robot pose.",
            "Euler convention is applied as documented; source CAD export semantics must be confirmed.",
            "No joint motion variables are applied; these are static datum-frame transforms.",
            "No collision, clearance, tolerance, mass-property, or physical-feasibility analysis is performed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="CAD manifest JSON file")
    parser.add_argument("--out", type=Path, help="Optional JSON report destination")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        report = evaluate_frame_transforms(manifest)
    except (OSError, json.JSONDecodeError, ManifestError) as exc:
        parser.exit(2, f"INVALID: {exc}" + chr(10))
    rendered = json.dumps(report, indent=2, sort_keys=True) + chr(10)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
