---
icon: material/numeric-7-circle
---

# Planar impact (shock)

<figure markdown="span">
  ![planar_impact](../images/examples/planar_impact.png){ width="800" }
  <figcaption>Velocity along the shock direction at 0.4, 0.8, 1.2 and 1.6 µs (frame of the sample at rest)</figcaption>
</figure>

A copper sample (6 mm) hits a rigid plane at 200 m/s with its left face (reverse ballistic), in uniaxial strain; its right
face is free. It is the shock given by a copper flyer at 400 m/s. The same deck is run with pure
elasticity, finite strain J2 plasticity ([`von_mises`](../User/ConstitutiveModels/von_mises.md), the base deck) and three viscoplastic models. Not a port of mpmxdem, and not compared with
experiments. There is no equation of state: the pressure comes from the Hencky elasticity.

## Deck

```yaml linenums="1"
--8<-- "docs/files/planar_impact.msp"
```

## Variants

Each variant is a second deck that replaces the constitutive model:

=== "Elastic"

    ```yaml
    --8<-- "docs/files/planar_impact_elastic.msp"
    ```

=== "Perzyna"

    ```yaml
    --8<-- "docs/files/planar_impact_perzyna.msp"
    ```

=== "Norton-Bingham"

    ```yaml
    --8<-- "docs/files/planar_impact_norton_bingham.msp"
    ```

=== "Johnson-Cook"

    ```yaml
    --8<-- "docs/files/planar_impact_johnson_cook.msp"
    ```

The viscosities of the Perzyna and Norton-Bingham variants are illustrative, not fitted.

## Key points

- **Reverse ballistic**: the rigid `Plane` is fixed and the sample arrives at -200 m/s, so the shocked material is at rest on
  the grid. With a sample at rest the shocked material crosses cells while stressed, and the cell-crossing error of the
  linear shape functions makes the plastic strain too high (up to 3 times, measured at 100 m/s). The analysis script converts back to the frame of
  the sample at rest.
- **Uniaxial strain**: [`slip_walls`](../User/NumericalScheme/index.md#grid-boundary-conditions) on the four sides.
- **Mass tolerance**: `tolmass: 1e-14`, about 1e-3 of the mass of a material point. With 1e-13 the stress at the free face is
  noisy (± 400 MPa).
- **Time step**: `dt: 2e-10`, 0.05 $h/c_p$. With 4e-10 (0.09 $h/c_p$) the elastic and Johnson-Cook cases become unstable at
  the free face after the release.
- **Artificial viscosity**: [`artificial_viscosity`](../User/NumericalScheme/index.md#artificial-viscosity) with
  `linear: 0.2`. Without it, the highest velocity in the elastic case at 1.2 µs is 241 m/s, with it
  207 m/s (plateau 200 m/s).

## Run

```bash linenums="1"
cd build-exampm/example/planar_impact
mkdir -p plastic && (cd plastic && ../../exaMPM ../planar_impact.msp --omp_num_threads 8)
for v in elastic perzyna norton_bingham johnson_cook; do
  mkdir -p $v && (cd $v && ../../exaMPM ../planar_impact.msp ../planar_impact_$v.msp --omp_num_threads 8)
done
python3 planar_impact_analysis.py      # needs numpy and matplotlib: planar_impact.png
```

## Results

Linear estimates: $c_p$ = 4586 m/s, bulk wave speed 3815 m/s, Hugoniot elastic limit
$\sigma_y (K/2G + 2/3)$ = 0.87 GPa, reached at 21.2 m/s, plateau at the impact velocity on the plane.

<div class="center-table" markdown>

| Model | Plateau, 1.2 µs (m/s) | Plastic strain | Velocity at 4.9–5.3 mm, 1.2 µs (m/s) | Free face, 1.6 µs (m/s) |
| :--- | ---: | ---: | ---: | ---: |
| elastic | 201.4 | 0 | 195.6 | 392 |
| von Mises (finite strain J2) | 200.9 | 0.0328 | 23.9 (elastic precursor) | 347 |
| Perzyna | 201.1 | 0.0317 | 40.7 | 266 |
| Norton-Bingham | 201.6 | 0.0315 | 37.7 | 293 |
| Johnson-Cook | 200.9 | 0.0355 | 13.3 | 349 |

</div>

- The elastic case has one front; plasticity splits it into an elastic precursor, at the velocity of the Hugoniot elastic
  limit, and a slower plastic front.
- Viscosity raises the velocity behind the precursor and spreads the plastic front.
- Johnson-Cook has a lower yield stress (A = 90 MPa): weaker precursor.
- The elastic wave reaches the free face at 1.3 µs. At 1.6 µs the plastic front is arriving: the free face still accelerates
  except in the elastic case (limit about 400 m/s).

!!! warning "Remaining noise"

    The velocity wiggles by several m/s near the fronts, and the moving unshocked part by about 4 m/s (light nodes of the free
    face). The stress of individual material points keeps a noise of about 17 % behind the front.
