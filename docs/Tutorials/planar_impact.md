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

<figure markdown="span">
  ![planar_impact_mfront_render](../images/examples/planar_impact_mfront_render.png){ width="1000" }
  <figcaption>Mean stress of the base model (finite strain J2): the shock (about 6.5 GPa) runs from the rigid wall to the
  free face; at 1.6 µs the release wave comes back from the free face. Cross-section enlarged 6 times.</figcaption>
</figure>

The picture comes from the MFront duplicate `planar_impact_mfront.msp`, identical to the base deck to round-off (see
[MFront examples](mfront_examples.md#planar-impact) and [Example images](../User/Outputs/visualization.md#example-images)).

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

With exaMPM built with MGIS, each of the five models also has an [MFront](../User/ConstitutiveModels/mfront.md)
duplicate (`planar_impact_mfront[_elastic|_perzyna|_norton_bingham|_johnson_cook].msp`). The duplicates give the same
profiles to round-off, see [MFront examples](mfront_examples.md#planar-impact). `planar_impact_mfront_small_strain.msp`
uses the small strain `J2Plasticity`.

## Key points

- **Reverse ballistic**: the rigid `Plane` is fixed and the sample arrives at -200 m/s, so the shocked material is at rest
  on the grid. The analysis script converts back to the frame of the sample at rest.
- **Shape functions and velocity transfer**: [`gimp`](../User/Grid/index.md#shape-functions) and
  [APIC](../User/NumericalScheme/index.md#velocity-transfer). In the elastic case at 1.2 µs, the stress noise behind the front
  is 2 % instead of 16 % with the default linear functions and FLIP transfer, and the velocity no longer oscillates. The run
  is 2 to 3 times longer.
- **Uniaxial strain**: [`slip_walls`](../User/NumericalScheme/index.md#grid-boundary-conditions) on the four sides.
- **Time step and mass tolerance**: `dt: 2e-10` (0.05 $h/c_p$) and `tolmass: 1e-14` (about 1e-3 of the mass of a material
  point) were chosen with the linear functions, where larger values are unstable or noisy at the free face.
- **Artificial viscosity**: [`artificial_viscosity`](../User/NumericalScheme/index.md#artificial-viscosity) with `linear: 0.2`.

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
| elastic | 200.0 | 0 | 199.9 | 400 |
| von Mises (finite strain J2) | 200.0 | 0.0308 | 24.1 (elastic precursor) | 389 |
| Perzyna | 200.0 | 0.0307 | 52.5 | 340 |
| Norton-Bingham | 200.0 | 0.0307 | 44.0 | 353 |
| Johnson-Cook | 200.0 | 0.0325 | 13.5 | 391 |

</div>

- The elastic case has one front; plasticity splits it into an elastic precursor, at the velocity of the Hugoniot elastic
  limit, and a slower plastic front.
- Viscosity raises the velocity behind the precursor and spreads the plastic front.
- Johnson-Cook has a lower yield stress (A = 90 MPa): weaker precursor.
- The elastic wave reaches the free face at 1.3 µs. At 1.6 µs the plastic front is arriving: the free face still accelerates
  except in the elastic case (limit about 400 m/s).

!!! note "Remaining noise"

    The first cells at the rigid plane are up to 9 m/s too fast, and the stress of individual material points keeps a noise
    of 1 to 2 % behind the front.
