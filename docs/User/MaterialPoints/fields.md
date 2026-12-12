---
icon: material/table
---

# Material Point Fields

All the material points share one field set, `MPMFieldSet` (declared in `include/exaMPM/fields.h`):

<div class="center-table" markdown>

| Field | Type | Meaning | mpmxdem (`MaterialPoint`) |
| :--- | :---: | :--- | :--- |
| `rx`, `ry`, `rz` | `double` | position | `pos` |
| `vx`, `vy`, `vz` | `double` | velocity | `vel` |
| `fx`, `fy`, `fz` | `double` | contact force from the obstacles | `f` |
| `id` | `uint64` | identifier | index in `MP` |
| `type` | `uint8` | group | `groupNb` |
| `mp_mass` | `double` | mass | `mass` |
| `mp_vol` | `double` | volume | `vol` |
| `mp_density` | `double` | mass density | `density` |
| `mp_stress` | `Mat3d` | total stress $\sigma$ | `stress` |
| `mp_strain` | `Mat3d` | total strain $\varepsilon$ (`von_mises`: elastic logarithmic strain) | `strain` |
| `mp_plastic_stress` | `Mat3d` | cumulated plastic stress correction | `plasticStress` |
| `mp_delta_strain` | `Mat3d` | strain increment of the step, used for the volume update | `deltaStrain` |
| `mp_prev_pos` | `Vec3d` | position at the previous step (friction) | `prev_pos` |
| `mp_F` | `Mat3d` | deformation gradient, identity at creation (`update_deformation`) | — |
| `mp_be` | `Mat3d` | elastic left Cauchy-Green tensor, identity at creation (`von_mises` and viscoplastic models) | — |
| `mp_eps_p` | `double` | equivalent plastic strain (`von_mises` and viscoplastic models) | — |
| `mp_temp_rise` | `double` | temperature rise by plastic heating (`johnson_cook`) | — |
| `mp_visc_p` | `double` | artificial viscous pressure (`artificial_viscosity`) | — |
| `mp_isv` | 24 `double` | internal state variables of an [MFront behaviour](../ConstitutiveModels/mfront.md) (never written by the ParaView / XYZ writers) | — |
| `mp_contact_dn`, `_fn`, `_ft1`, `_ft2` | `Mat3d` | contact history with each obstacle | `Neighbor::dn, fn, ft` |

</div>

The contact history fields hold one value per obstacle: component `o` (`m11, m12, ..., m33`) is the history for
obstacle `o`, hence at most **9 obstacles**.

The ParaView output writes `id`, `type`, `vx`, `vy`, `vz`, `mp_mass`, `mp_vol`, `mp_stress` and `mp_strain` by
default, the XYZ output `id`, `type`, the velocity, `mp_mass`, `mp_vol`, `mp_stress` and `mp_eps_p` (see
[Outputs](../Outputs/index.md)).
