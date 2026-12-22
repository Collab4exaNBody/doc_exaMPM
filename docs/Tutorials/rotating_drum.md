---
icon: material/numeric-9-circle
---

# Rotating drum

<figure markdown="span">
  ![rotating_drum](../images/examples/rotating_drum.gif){ width="480" }
  <figcaption>Elastic cube in a drum turning at 2 rad/s, first 4 s (real time); colour = von Mises stress</figcaption>
</figure>

A soft elastic cube lies at the bottom of a hollow cylinder that starts turning at 2 rad/s. The friction of the wall
drags the cube up, until it tips over and falls back; it then swings and tumbles in the drum. The drum is a
[`Drum`](../User/Obstacles/drum.md) obstacle, an exaMPM addition (no mpmxdem counterpart).

## Setup

<div class="center-table" markdown>

| | |
| :--- | :--- |
| Drum | radius 0.5 m, length 0.5 m, axis z, ω = 2 rad/s (wall speed 1 m/s, one turn in 3.14 s) |
| Drum ends | frictionless walls (`slip_walls`, z = h and z = h + 0.5 m) |
| Cube | 0.2 m, 4096 material points (16³, size h/2), 0.2 mm above the wall |
| Material | Hencky elasticity, E = 1 MPa, ν = 0.3, ρ = 1000 kg/m³ (c_p = 37 m/s) |
| Contact | k_n = 5·10⁴ N/m, k_t = k_n/2, μ = 0.8, e_n² = 0.5 |
| Grid | h = 0.025 m, 45 × 45 × 23 nodes |
| Time step | 5·10⁻⁵ s = 0.07 h/c_p, 80000 steps (4 s) |

</div>

## Deck

```yaml linenums="1"
--8<-- "docs/files/rotating_drum.msp"
```

## Key points

- **Drum**: `Drum 0 0.55 0.55 0.025 0.5 0.5 0.0 0.0 1.0 2.0` = side wall from (0.55, 0.55, 0.025) along z, radius and
  length 0.5 m, 2 rad/s. The friction uses the velocity of the wall, so the drum drags the cube; `print_obstacles:
  { driven: true }` logs the contact force on the drum (it carries the weight of the cube, 78 N, when the cube rests on
  the wall).
- **Elastic law under large rotations**: the cube turns by several radians. `hooke_elasticity` (small strain, no
  objective rate) would build up stresses under a rigid rotation. The deck uses `von_mises` with a yield stress that is
  never reached and `mpm_kinematics: update_deformation`: Hencky hyperelasticity on $\mathbf{b}_e$, exact under
  rigid rotations.
- **No `check_proximity`** (`mpm_prox_period` huge): its reset of $d_n$ doubles the force of a loaded material point for
  one step, and the cube stays long in contact with the wall.
- **Grid**: the domain starts at $-h/2$ (nodes at $i h$) and the drum ends lie on node planes, as `slip_walls` needs.

## Results

The bounding box of the material points (centre angle measured from the bottom, positive in the direction of the
rotation) shows the phases of the motion:

<div class="center-table" markdown>

| Time | Motion |
| :--- | :--- |
| 0 – 0.7 s | the cube rides up with the wall (contact on one lower edge), up to about 70° |
| 0.7 – 1.2 s | it tips over, falls across the drum and hits the bottom |
| 1.2 – 2.3 s | it swings past the bottom up to −30°, comes back and is dragged up again (≈ 45°) |
| after 2.3 s | the tumbling breaks the symmetry along the axis: the cube also turns out of the xy plane |

</div>

The stress in the cube is mostly the elastic vibration left by the impacts (no damping in the material); its noise from
cell to cell comes from the linear shape functions (`shape_function: gimp` or `bspline` smooth it, at 2 to 3 times the
cost).

<figure markdown="span">
  ![rotating_drum](../images/examples/rotating_drum.png){ width="700" }
  <figcaption>t = 0, 0.4 s (dragged up), 0.7 s (tipping point) and 1.0 s (falling)</figcaption>
</figure>

## Very soft variant

<figure markdown="span">
  ![rotating_drum_soft](../images/examples/rotating_drum_soft.gif){ width="480" }
  <figcaption>Same drum with a cube 33 times softer (E = 30 kPa), first 4 s (real time)</figcaption>
</figure>

`rotating_drum_soft.msp`, given as a second deck, makes the cube jelly-like: E = 30 kPa (c_p = 6.4 m/s), contact
stiffness scaled with E, dt = 2·10⁻⁴ s. The weight alone compresses the cube by about 7 %; it flattens and shears at
each landing (strain ≈ v/c_p ≈ 0.4) and then rings elastically.

```yaml linenums="1"
--8<-- "docs/files/rotating_drum_soft.msp"
```

<figure markdown="span">
  ![rotating_drum_soft](../images/examples/rotating_drum_soft.png){ width="700" }
  <figcaption>Dragged up, landing, sheared, rebound</figcaption>
</figure>

!!! warning "Softness limit"

    E = 30 kPa is about the softest cube that this case runs reliably. At E = 10 kPa the cube falls back at almost
    c_p (3.7 m/s): the elastic waves reach J ≈ 0.5 / 1.6 inside the cube and a material point inverts
    (`von_mises: inverted material point`) after 1.7 to 3 s, whatever the time step, B-splines, PIC/FLIP or the
    contact stiffness. Artificial viscosity with PIC/FLIP only delays it (the run then depends on the number of threads).

## Run

```bash linenums="1"
cd build-exampm/example/rotating_drum
../exaMPM rotating_drum.msp --omp_num_threads 4      # 80000 steps, about 2 minutes
../exaMPM rotating_drum.msp rotating_drum_soft.msp --omp_num_threads 4   # very soft cube: 20000 steps, 30 s
```

The ctests run 400 steps of each (`rotating_drum_check.msp`, `rotating_drum_soft_check.msp`): the cube lands on the
wall and the friction starts dragging it.
The picture and the animation are made with `scripts/render_rotating_drum.py`, see
[Example images](../User/Outputs/visualization.md#example-images).
