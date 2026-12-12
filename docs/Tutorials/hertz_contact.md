---
icon: material/numeric-8-circle
---

# Hertz contact

<figure markdown="span">
  ![hertz_contact_mfront](../images/examples/hertz_contact_mfront.png){ width="900" }
  <figcaption>Indentation δ = 0.04 R, symmetry plane z = 0: vertical stress and von Mises stress, divided by the Hertz
  pressure p0</figcaption>
</figure>

A rigid sphere is pushed into a linear elastic block, and the result is compared with Hertz theory. The case follows
the Hertz3D test of example 9 of
[mfem-mgis-examples](https://github.com/thelfer/mfem-mgis-examples/tree/9-add-third-medium-contact-examples/ex9)
(sphere on a flat, quarter model). The elastic law is an [MFront behaviour](mfront_examples.md), so the example needs
exaMPM built with MGIS.

## Setup

<figure markdown="span">
  ![hertz_contact_mfront_initial](../images/examples/hertz_contact_mfront_initial.png){ width="600" }
  <figcaption>Initial state: quarter of a disc of material points and the rigid sphere</figcaption>
</figure>

<div class="center-table" markdown>

| | mfem-mgis ex9 | exaMPM |
| :--- | :--- | :--- |
| Foundation | quarter of a disc, radius W = 2 R, height Hf = 0.9 R | same, 248k material points (h = 0.045 R) |
| Material | `ElasticityHertz.mfront`, E = 210 GPa, ν = 0.3 | `Elasticity.mfront`, same values |
| Indenter | elastic sphere (10 E), R = 1 m | rigid `Sphere` obstacle, R = 1 m |
| Contact | third medium | penalty material point / obstacle contact, frictionless, elastic |
| Base | x and y fixed | frictionless wall (`slip_walls`) |
| Loading | 0.05 m in 50 static steps (gap 0.01 m) | 0.05 m at 5 m/s, explicit (gap 0.01 m) |

</div>

For a rigid sphere on an elastic half-space, Hertz theory gives the force on the full sphere, the contact radius and the
maximum pressure, with δ the indentation (indenter displacement minus the gap):

$$
F = \frac{4}{3} E^* \sqrt{R}\, \delta^{3/2}, \qquad a = \sqrt{R \delta}, \qquad p_0 = \frac{3F}{2 \pi a^2},
\qquad E^* = \frac{E}{1 - \nu^2} .
$$

The quarter model carries F/4.

## Deck

```yaml linenums="1"
--8<-- "docs/files/hertz_contact_mfront.msp"
```

## Key points

- **Material points**: `set_mp_grid` with `shape: cylinder` and the optional `center` and `radius`, to fill a quarter of
  a disc.
- **Indenter**: a `Sphere` obstacle driven in velocity (`velocity` mode). `print_obstacles: { driven: true }` logs its
  position and force.
- **Shape functions**: quadratic B-splines (`shape_function: bspline`). With linear shape functions, the force is about
  10 % higher. B-splines need one node layer beyond the walls, so the model is shifted by one cell along x, y and z.
- **Kinematics**: `update_deformation` (V = det F V0), 3 % closer to Hertz than mpmxdem's `update_volume`.
- **Contact history**: `mpm_prox_period` is set very high. `check_proximity` resets the stored penetration but keeps
  the force, so a loaded material point would see its force doubled for one step.
- **Time step**: 0.5 µs, about $0.07\,h/c_p$. The indenter moves at 5 m/s, slow enough for a nearly quasi-static
  response: halving the velocity changes the force by less than 0.2 %.

## Run

```bash linenums="1"
export LD_LIBRARY_PATH=${TFEL_INSTALL_DIR}/lib:$LD_LIBRARY_PATH
cd build-exampm/example/hertz_contact_mfront
../exaMPM hertz_contact_mfront.msp --omp_num_threads 8 | tee hertz.log      # 20000 steps
python3 hertz_contact_analysis.py hertz.log --plot hertz_contact_force.png --local mpm_xyz \
        --xyz mpm_xyz/mpm_000020000.xyz                                       # needs numpy and matplotlib
```

The full run takes about 40 minutes on 8 CPU threads. It writes 10 XYZ frames of 88 MB each in `mpm_xyz/`.

`hertz_contact_analysis.py` reads the force on the sphere from the log, and prints and plots it against Hertz theory.
`--xyz` draws the stress figures and `--local` gives the comparison described below.

## Results

### Force

<figure markdown="span">
  ![hertz_contact_mfront_force](../images/examples/hertz_contact_mfront_force.png){ width="900" }
</figure>

The force is above Hertz theory, by 2 to 24 %. This is expected: the foundation is only 0.9 R thick and its base is
fixed, so it is stiffer than the half-space of the theory. The mfem-mgis script `hertz3D.gp` notes the same effect.

To remove most of this effect, the analysis measures the indentation relative to the material point of the axis at
depth Hf/2, instead of the base. It compares that local indentation with the exact half-space solution at the same
depth. That solution is the Hertz pressure integrated along the axis (Johnson, *Contact Mechanics*, 1985, eq. 3.45).

<div class="center-table" markdown>

| δ / R | F / F Hertz | F / F half-space (local indentation) |
| ---: | ---: | ---: |
| 0.0025 | 1.09 | 1.045 |
| 0.0088 | 1.07 | 0.973 |
| 0.0150 | 1.10 | 0.979 |
| 0.0213 | 1.15 | 1.006 |
| 0.0275 | 1.19 | 1.017 |
| 0.0338 | 1.22 | 1.026 |
| 0.0400 | 1.24 | 1.025 |

</div>

With the local indentation, the force matches the half-space solution within 3 % once the contact radius spans more
than two cells. At the first point, the contact radius is about one cell.

The result is converged in h: at δ = 0.04 R, a grid twice as coarse gives the same ratio to within 1 %.

### Contact pressure and stresses

<figure markdown="span">
  ![hertz_contact_mfront_pressure](../images/examples/hertz_contact_mfront_pressure.png){ width="900" }
</figure>

The pressure is read on the second layer of material points, 1.5 material point below the surface. The top layer
receives the contact force as a nodal force, which its own stress does not carry. As in mfem-mgis, the profile is
compared with Hertz at the measured force. It matches inside the contact radius, with a tail about one cell wide
beyond it.

On the first figure, the von Mises stress peaks below the surface, at about 0.48 a under the contact, as Hertz theory
predicts. At δ = 0.04 R, p0 / E* ≈ 0.14: the strains are well beyond the small strain range of Hertz theory.

## Regression check

The ctest `Example_ExaMPM_hertz_contact_mfront` runs 100 steps with `hertz_contact_mfront_check.msp`, in which the
sphere starts 2 mm inside the foundation.
