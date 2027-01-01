#!/usr/bin/env python3
"""Analytical workspace and IK screening for one yaw-pitch-pitch hexapod leg.

Geometry-only: no link thickness, collisions, contact forces, structural loads,
actuator limits, or whole-body stability. Lengths are metres; angles are radians.
"""
from __future__ import annotations
import argparse
import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LegGeometry:
    base_x: float
    base_y: float
    base_z: float
    azimuth: float
    coxa: float
    femur: float
    tibia: float
    yaw_limits: tuple[float, float]
    hip_limits: tuple[float, float]
    knee_limits: tuple[float, float]

    @classmethod
    def from_dict(cls, data: dict) -> "LegGeometry":
        a, leg, limits = data["attachment"], data["leg"], data["leg"]["joint_limits_rad"]
        obj = cls(
            float(a["x"]), float(a["y"]), float(a["z"]), float(a["azimuth_rad"]),
            float(leg["coxa_offset_m"]), float(leg["femur_length_m"]),
            float(leg["tibia_length_m"]), tuple(map(float, limits["yaw"])),
            tuple(map(float, limits["hip"])), tuple(map(float, limits["knee"])),
        )
        obj.validate()
        return obj

    def validate(self) -> None:
        values = (self.base_x, self.base_y, self.base_z, self.azimuth, self.coxa,
                  self.femur, self.tibia, *self.yaw_limits, *self.hip_limits, *self.knee_limits)
        if not all(math.isfinite(v) for v in values):
            raise ValueError("All geometry and limit values must be finite.")
        if self.coxa < 0 or self.femur <= 0 or self.tibia <= 0:
            raise ValueError("Coxa offset must be >= 0; link lengths must be > 0.")
        for name, limits in (("yaw", self.yaw_limits), ("hip", self.hip_limits), ("knee", self.knee_limits)):
            if len(limits) != 2 or limits[0] >= limits[1]:
                raise ValueError(f"{name} limits must have minimum < maximum.")


def forward_kinematics(g: LegGeometry, q0: float, q1: float, q2: float) -> tuple[float, float, float]:
    """Return nominal point-foot position in the body frame."""
    az = g.azimuth + q0
    rho = g.coxa + g.femur * math.cos(q1) + g.tibia * math.cos(q1 + q2)
    return (g.base_x + rho * math.cos(az),
            g.base_y + rho * math.sin(az),
            g.base_z - g.femur * math.sin(q1) - g.tibia * math.sin(q1 + q2))


def _equivalent_angles(angle: float, limits: tuple[float, float]) -> list[float]:
    lo, hi = limits
    k0 = math.ceil((lo - angle) / (2 * math.pi))
    k1 = math.floor((hi - angle) / (2 * math.pi))
    return [angle + 2 * math.pi * k for k in range(k0, k1 + 1)]


def inverse_kinematics(g: LegGeometry, target: tuple[float, float, float], tol: float = 1e-10) -> list[tuple[float, float, float]]:
    """Return all yaw-pitch-pitch point-foot solutions within joint limits."""
    x, y, z = map(float, target)
    if not all(math.isfinite(v) for v in (x, y, z)):
        raise ValueError("Target coordinates must be finite.")
    dx, dy = x - g.base_x, y - g.base_y
    rho = math.hypot(dx, dy)
    if rho <= tol:
        return []
    yaw_candidates = _equivalent_angles(math.atan2(dy, dx) - g.azimuth, g.yaw_limits)
    if not yaw_candidates:
        return []
    u, v = rho - g.coxa, g.base_z - z
    d2 = u * u + v * v
    lf, lt = g.femur, g.tibia
    cos_q2 = (d2 - lf * lf - lt * lt) / (2 * lf * lt)
    if cos_q2 < -1 - tol or cos_q2 > 1 + tol:
        return []
    cos_q2 = min(1.0, max(-1.0, cos_q2))
    solutions = []
    for q2 in (math.acos(cos_q2), -math.acos(cos_q2)):
        q1 = math.atan2(v, u) - math.atan2(lt * math.sin(q2), lf + lt * math.cos(q2))
        if not (g.knee_limits[0] - tol <= q2 <= g.knee_limits[1] + tol):
            continue
        if not (g.hip_limits[0] - tol <= q1 <= g.hip_limits[1] + tol):
            continue
        for q0 in yaw_candidates:
            candidate = (q0, q1, q2)
            if math.dist(forward_kinematics(g, *candidate), (x, y, z)) <= 1e-7:
                if not any(max(abs(a-b) for a,b in zip(candidate, old)) <= 1e-9 for old in solutions):
                    solutions.append(candidate)
    return solutions


def normalized_manipulability(g: LegGeometry, q0: float, q1: float, q2: float) -> float:
    """Dimensionless |det J|/(Lf+Lt)^3 for the ideal 3R point-foot map."""
    rho = g.coxa + g.femur * math.cos(q1) + g.tibia * math.cos(q1 + q2)
    return abs(rho * g.femur * g.tibia * math.sin(q2)) / (g.femur + g.tibia) ** 3


def _grid(limits: tuple[float, float], count: int):
    if count < 2:
        raise ValueError("Each joint sample count must be >= 2.")
    lo, hi = limits
    for i in range(count):
        yield lo + (hi - lo) * i / (count - 1)


def sample_workspace(g: LegGeometry, samples: dict[str, int]) -> list[dict[str, float]]:
    rows = []
    for q0 in _grid(g.yaw_limits, int(samples["yaw"])):
        for q1 in _grid(g.hip_limits, int(samples["hip"])):
            for q2 in _grid(g.knee_limits, int(samples["knee"])):
                signed_rho = g.coxa + g.femur * math.cos(q1) + g.tibia * math.cos(q1 + q2)
                # This screening model assumes an outward-facing leg; configurations
                # that fold the foot through the yaw axis are excluded.
                if signed_rho <= 0.0:
                    continue
                x, y, z = forward_kinematics(g, q0, q1, q2)
                radial = signed_rho
                rows.append({
                    "q_yaw_rad": q0, "q_hip_rad": q1, "q_knee_rad": q2,
                    "x_m": x, "y_m": y, "z_m": z, "radial_reach_m": radial,
                    "normalized_manipulability": normalized_manipulability(g, q0, q1, q2),
                })
    return rows


def summarize(rows: list[dict[str, float]]) -> dict:
    if not rows:
        raise ValueError("No workspace samples.")
    keys = ("x_m", "y_m", "z_m", "radial_reach_m")
    bounds = {k: {"min": min(r[k] for r in rows), "max": max(r[k] for r in rows)} for k in keys}
    m = [r["normalized_manipulability"] for r in rows]
    return {
        "sample_count": len(rows), "bounds_m": bounds,
        "normalized_manipulability": {
            "min": min(m), "max": max(m),
            "near_singular_fraction_below_1e-3": sum(v < 1e-3 for v in m) / len(m),
        },
        "limitations": [
            "Joint-grid sampling is an approximation, not a continuous workspace proof.",
            "No link thickness, actuator envelopes, cables, self/body collision, or neighboring legs.",
            "No contact-force, stability, torque, speed, thermal, or power feasibility.",
            "Point-foot model; foot geometry and contact offsets are omitted.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    args = parser.parse_args()
    data = json.loads(args.config.read_text(encoding="utf-8"))
    geometry = LegGeometry.from_dict(data)
    rows = sample_workspace(geometry, data["sampling"])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    args.summary.write_text(json.dumps(summarize(rows), indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} sampled points to {args.out}")
    print(f"Wrote workspace summary to {args.summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
