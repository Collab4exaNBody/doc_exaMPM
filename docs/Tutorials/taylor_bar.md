---
icon: material/numeric-6-circle
---

# Taylor bar impact

<figure markdown="span">
  ![taylor_bar](../images/examples/taylor_bar.png){ width="800" }
  <figcaption>t = 70 µs, end of the run; colour: equivalent plastic strain</figcaption>
</figure>

A copper cylinder (L0 = 25.4 mm, D0 = 7.6 mm, 143k material points) hits a rigid frictionless wall at 190 m/s
and mushrooms. Finite strain J2 plasticity; this example is not a port of mpmxdem.

## Deck

```yaml linenums="1"
--8<-- "docs/files/taylor_bar.msp"
```

## Key points

- **Material points**: `set_mp_grid` with `shape: cylinder` and an initial `velocity`.
- **Material**: [`von_mises`](../User/ConstitutiveModels/von_mises.md) with `mpm_kinematics: update_deformation`.
- **Wall**: a `Plane` with a stiff (`kn` ≈ 10 E × MP size), elastic (`en2` = 1) and frictionless contact law.
- **Mass tolerance**: a material point weighs 7.1e-8 kg, so the default `tolmass` (1e-6 kg) would ignore every node.
  Much smaller values than the deck's 1e-9 make the material point velocities blow up (`g2p_velocity` divides by the
  nodal mass).
- **Time step**: 10 ns, about $0.11\,h/c_p$ ($c_p$: P-wave speed). $0.23\,h/c_p$ diverges
  (seen at h = 0.2 mm).
- **Outputs**: XYZ trajectory for OVITO (about 46 MB per frame) and final positions in `mpm_mppos/`. ParaView output
  is off: set `mpm_vtk_output: mpm_write_paraview` to get it.

## Run

```bash linenums="1"
cd build-exampm/example/taylor_bar
../exaMPM taylor_bar.msp --omp_num_threads 8      # full run, 7000 steps (70 us)
python3 taylor_bar_analysis.py                    # needs numpy
../exaMPM taylor_bar.msp --set-global-simulation_end_iteration 99 --set-global-mpm_log_period 50   # short run (ctest)
```

The full run takes about 4 minutes on 8 CPU threads or on a laptop GPU (`--nogpu false`).

`taylor_bar_analysis.py` reads the last `mpm_mppos/mpPos*.txt` and prints the final length L1, the mushroom diameter
D1, the undeformed length X and the yield stress given by Taylor's 1948 formula

$$
\frac{\sigma_y}{\rho v^2} = \frac{L_0 - X}{2\,(L_0 - L_1)\,\ln(L_0 / X)} .
$$

Its options (`--size`, `--L0`, `--D0`, `--rho`, `--v`, `--sigma`, `--centre`, `--tol`) default to the values of the deck.

## Grid convergence

Material points of side h/2, `dt` ≈ $0.1\,h/c_p$, `kn` and `tolmass` scaled with the material point mass:

<div class="center-table" markdown>

| h (mm) | MPs | L1/L0 | D1/D0 |
| ---: | ---: | ---: | ---: |
| 0.8 | 18k | 0.797 | 1.75 |
| 0.4 (this deck) | 143k | 0.753 | 1.87 |
| 0.2 | 1.15M | 0.749 | 1.90 |

</div>

These results have not been compared with reference data yet. The [MFront duplicate](mfront_examples.md#taylor-bar)
(same model written in MFront) gives $L_1/L_0$ = 0.7529 and $D_1/D_0$ = 1.873 at $h$ = 0.4 mm.

!!! tip "Small strain variant"

    The deck header gives a Tresca variant with mpmxdem's kinematics: `mohr_coulomb` with `friction_angle: 0`,
    `dilatancy_angle: 0`, `cohesion: 200e6` and `objective_rate: true`, without the `mpm_kinematics` line.
