#!/usr/bin/env python3
"""
Optik- und Kinematik-Rechner fuer segmentierte DIY-Spiegelteleskope (Plan 1: D114 / Plan 2: D203).

Berechnet per 3D-Raytracing:
- Optimalen Kippwinkel und Piston-Vorversatz (z0) der aeusseren Spiegelringe
- Restaberration (RMS-Spotradius, max. Spotdurchmesser, Astigmatismus)
- Schrittaufloesung und Hubbedarf fuer die 3-Punkt-Aktuatoren (28BYJ-48 oder NEMA 17)
"""

import argparse
import math
from dataclasses import dataclass


@dataclass
class MirrorSpec:
    name: str
    diameter_mm: float
    focal_length_mm: float
    conic: float  # 0.0 = sphaerisch, -1.0 = parabolisch


@dataclass
class RingResult:
    ring_index: int
    ring_radius_mm: float
    optimal_z0_mm: float
    tilt_deg: float
    distance_to_focus_mm: float
    rms_radius_um: float
    rms_arcsec: float
    max_spot_dia_um: float
    max_spot_arcsec: float
    airy_dia_um: float
    airy_arcsec: float


def trace_ring_optimal(spec: MirrorSpec, ring_index: int, ring_radius_mm: float) -> RingResult:
    """Sucht den optimalen Piston-Vorversatz z0, der den RMS-Spot am gemeinsamen Fokus minimiert."""
    D = spec.diameter_mm
    F = spec.focal_length_mm
    R = 2.0 * F
    conic = spec.conic

    airy_mm = 2.44 * 0.00055 * (F / D)  # 550 nm Gruenlicht

    if ring_radius_mm == 0.0:
        z_candidates = [0.0]
    else:
        z_est = (ring_radius_mm ** 2) / (2.0 * F)
        z_candidates = [z_est + i * 0.25 for i in range(-60, 61)]

    best = None
    for z0 in z_candidates:
        dx = -ring_radius_mm
        dz = F - z0
        dist = math.hypot(dx, dz)
        rx, rz = dx / dist, dz / dist

        nx, nz = rx, 1.0 + rz
        n_len = math.hypot(nx, nz)
        nx, nz = nx / n_len, nz / n_len
        theta = math.atan2(-nx, nz)

        spots = []
        grid_n = 8
        for i in range(-grid_n, grid_n + 1):
            for j in range(-grid_n, grid_n + 1):
                u = (i / grid_n) * (D / 2.0)
                v = (j / grid_n) * (D / 2.0)
                rho2 = u * u + v * v
                if rho2 > (D / 2.0) ** 2:
                    continue

                sq = math.sqrt(R * R - (1.0 + conic) * rho2)
                w = rho2 / (R + sq)
                dw_du = u / sq
                dw_dv = v / sq
                ln_len = math.sqrt(dw_du * dw_du + dw_dv * dw_dv + 1.0)
                lnx, lny, lnz = -dw_du / ln_len, -dw_dv / ln_len, 1.0 / ln_len

                px = ring_radius_mm + u * nz + w * nx
                py = v
                pz = z0 - u * nx + w * nz

                gnx = lnx * nz + lnz * nx
                gny = lny
                gnz = -lnx * nx + lnz * nz

                dot = -gnz
                refx = -2.0 * dot * gnx
                refy = -2.0 * dot * gny
                refz = -1.0 - 2.0 * dot * gnz

                t = (F - pz) / refz
                spots.append((px + t * refx, py + t * refy))

        cx = sum(x for x, _ in spots) / len(spots)
        cy = sum(y for _, y in spots) / len(spots)
        rms_mm = math.sqrt(sum((x - cx) ** 2 + (y - cy) ** 2 for x, y in spots) / len(spots))
        max_r_mm = max(math.hypot(x - cx, y - cy) for x, y in spots)

        if best is None or rms_mm < best[0]:
            best = (rms_mm, max_r_mm, z0, math.degrees(theta), dist)

    rms_mm, max_r_mm, z0_opt, tilt_deg, dist = best
    return RingResult(
        ring_index=ring_index,
        ring_radius_mm=ring_radius_mm,
        optimal_z0_mm=z0_opt,
        tilt_deg=tilt_deg,
        distance_to_focus_mm=dist,
        rms_radius_um=rms_mm * 1000.0,
        rms_arcsec=(rms_mm / F) * 206265.0,
        max_spot_dia_um=2.0 * max_r_mm * 1000.0,
        max_spot_arcsec=(2.0 * max_r_mm / F) * 206265.0,
        airy_dia_um=airy_mm * 1000.0,
        airy_arcsec=(airy_mm / F) * 206265.0,
    )


def print_kinematics(mount_radius_mm: float, pitch_mm: float, steps_per_rev: int, focal_length_mm: float) -> None:
    lever_mm = 1.5 * mount_radius_mm
    step_um = (pitch_mm / steps_per_rev) * 1000.0
    mirror_tilt_arcsec = (step_um / 1000.0 / lever_mm) * 206265.0
    beam_shift_arcsec = 2.0 * mirror_tilt_arcsec
    focal_shift_um = (beam_shift_arcsec / 206265.0) * focal_length_mm * 1000.0

    print("\n--- 3-Punkt-Aktuator-Kinematik ---")
    print(f"Aufhaengungsradius R_mount : {mount_radius_mm:.1f} mm (Hebelarm: {lever_mm:.1f} mm)")
    print(f"Gewindesteigung            : {pitch_mm:.2f} mm/U, Schritte/U: {steps_per_rev}")
    print(f"Linearhub pro Schritt      : {step_um:.3f} um")
    print(f"Strahlversatz pro Schritt  : {beam_shift_arcsec:.2f}\" ({focal_shift_um:.2f} um in der Brennebene)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Optik- und Kinematik-Analyse fuer Hex-Spiegelteleskop")
    parser.add_argument(
        "--preset",
        choices=["d114", "d203"],
        default="d114",
        help="Preset: d114 (Plan 1: 7x D114F900) oder d203 (Plan 2: 7x D203F1600 + NEMA 17)",
    )
    parser.add_argument("--mirrors", type=int, choices=[7, 19], default=7, help="Anzahl Spiegel (7 oder 19)")
    args = parser.parse_args()

    if args.preset == "d114":
        mirror_dia = 114.0
        ring_pitch = 128.0
        mount_radius = 45.0
        screw_pitch = 0.5
        steps_per_rev = 4096
        ref_focal = 900.0
        specs = [
            MirrorSpec("D114F900 Sphaerisch (Plan 1 empfohlen)", 114.0, 900.0, 0.0),
            MirrorSpec("D114F450 Parabolisch (Vergleich)", 114.0, 450.0, -1.0),
        ]
    else:
        mirror_dia = 203.0
        ring_pitch = 222.0
        mount_radius = 72.0
        screw_pitch = 1.0
        steps_per_rev = 3200  # NEMA 17 bei 1/16 Mikroschritt
        ref_focal = 1600.0
        specs = [
            MirrorSpec("D203F1600 Sphaerisch (Plan 2 empfohlen)", 203.0, 1600.0, 0.0),
            MirrorSpec("D203F750 Sphaerisch (Alibaba-Vergleich)", 203.0, 750.0, 0.0),
        ]

    ring_radii = [(0, 0.0), (1, ring_pitch)]
    if args.mirrors == 19:
        ring_radii.append((2, ring_pitch * math.sqrt(3.0)))
        ring_radii.append((3, ring_pitch * 2.0))

    area_1 = math.pi * (mirror_dia / 2.0) ** 2
    area_n = args.mirrors * area_1
    eq_dia = 2.0 * math.sqrt(area_n / math.pi)
    outer_dia = 2.0 * ring_radii[-1][1] + mirror_dia

    print(f"=== Preset {args.preset.upper()}: {args.mirrors} x {mirror_dia:.0f} mm Spiegel (Abstand {ring_pitch:.0f} mm) ===")
    print(f"Lichtsammelflaeche         : {area_n / 100.0:.1f} cm^2 (aequivalent zu D = {eq_dia:.1f} mm Einzelspiegel)")
    print(f"Aeusserer Spiegeldurchm.   : {outer_dia:.1f} mm")
    print(f"Benoetigte Aktuatoren      : {args.mirrors * 3} Motoren")

    for spec in specs:
        print(f"\n=== {spec.name} (D={spec.diameter_mm:.0f} mm, F={spec.focal_length_mm:.0f} mm) ===")
        for idx, rad in ring_radii:
            res = trace_ring_optimal(spec, idx, rad)
            print(
                f"  Ring {res.ring_index} (r={res.ring_radius_mm:5.1f} mm): "
                f"Kipp={res.tilt_deg:4.2f} deg | z0={res.optimal_z0_mm:+5.1f} mm | "
                f"RMS={res.rms_radius_um:5.1f} um ({res.rms_arcsec:5.1f}\") | "
                f"Spot-Dia={res.max_spot_dia_um:6.0f} um ({res.max_spot_arcsec:6.1f}\") | "
                f"Airy={res.airy_dia_um:4.1f} um ({res.airy_arcsec:4.2f}\")"
            )

    print_kinematics(mount_radius, screw_pitch, steps_per_rev, ref_focal)


if __name__ == "__main__":
    main()
