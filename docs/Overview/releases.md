---
icon: octicons/versions-16
---

# Code evolution

## **Versioning**

`exaMPM` has no release yet: use the `main` branch. The version printed at startup comes from `project(exaMPM
VERSION ...)` in `CMakeLists.txt` (currently `0.1.0`).

## **Compatibility with onika, exaNBody & mpmxdem**

<div align="center" markdown="1">
  | exaMPM | exaNBody | onika | mpmxdem | TFEL / MGIS (optional) |
  |:------:|:--------:|:-----:|:-------:|:-------:|
  | main   | main     | main  | branch `add_cmake` | 5.1.0 / 3.1 |
</div>

The continuous integration of exaMPM builds onika and exaNBody from their `main` branches and mpmxdem from its
`add_cmake` branch, so these are the combinations known to work.

## **Development notes**

??? note "Current development (main)"

    **✨ Features**

    - Port of the five portable 3D examples of mpmxdem: `sphereImpactingStructure`, `config#A1`, `sphereOnSlope`,
      `slopeTwoLayers`, `piles_one`.
    - Obstacles `Sphere`, `Plane`, `Cylinder`, `LeftBiplanar` and the Blender obstacles `Plane2`, `Sphere2`.
    - Material point setup: `set_mp_grid`, `blender_set_mp_grid` (coordinate files and STL), `blender_modify_mp`,
      `move_mp`, `set_k0_stress`.
    - Constitutive models `mohr_coulomb` and `hooke_elasticity`.
    - GPU port of every per-MP and per-node kernel.
    - Finite strain: deformation gradient `mp_F` (`update_deformation`, hook `mpm_kinematics`) and J2 plasticity
      `von_mises`; Jaumann rotation in `mohr_coulomb` (`objective_rate`).
    - Viscoplastic models `perzyna`, `norton_bingham`, `johnson_cook`; `artificial_viscosity` for shocks; `slip_walls`
      (grid boundary conditions). New example `planar_impact`.
    - `set_mp_grid`: `shape: cylinder` and initial `velocity`.
    - New example `taylor_bar` (copper Taylor impact) with its analysis script.
    - Obstacle `Drum` (not in mpmxdem: hollow cylinder rotating at an imposed angular velocity, with friction) and
      new example `rotating_drum` (elastic cube in a rotating drum, very soft variant `rotating_drum_soft`).
    - Extended XYZ output for OVITO (`mpm_xyz_output: mpm_write_xyz`).
    - Regression checks: `check_simulation_state` and `<name>_check.msp` decks run by `ctest`.
    - MFront behaviours through MGIS (`mfront` operator, optional plugin `exaMPMMFront`, field `mp_isv`, automatic
      substepping); MFront duplicates `taylor_bar_mfront`, `sphere_impacting_structure_mfront`,
      `slope_two_layers_mfront`, `planar_impact_mfront[_small_strain]`.
    - exaDEM-like log line (`simulation_state`, `print_simulation_state`) and ParaView outputs of the obstacles.

    **⚡ Performance**

    - The per-node operators only loop over the nodes of the material point stencils (`active_nodes`, listed by
      `reset_nodes`), and `update_mp_cells` runs once, in `mpm_init`.

    **🧪 Differences with mpmxdem**

    - `Plane` and `Plane2` tangent vectors are normalized (`obstacles: { legacy_plane: true }` restores mpmxdem's
      behaviour).
    - The constitutive model is chosen by material point group (see
      [Constitutive Models](../User/ConstitutiveModels/index.md)).
