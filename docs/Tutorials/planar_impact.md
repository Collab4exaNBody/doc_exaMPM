---
icon: material/numeric-7-circle
---

# Planar impact (shock)

<figure markdown="span">
  ![planar_impact](../images/examples/planar_impact.png){ width="800" }
  <figcaption>Velocity along the shock direction in the target, at 0.4, 0.8 and 1.2 µs</figcaption>
</figure>

A copper flyer (6 mm) hits a copper target (6 mm) at 200 m/s, in uniaxial strain. The same deck is run with pure
elasticity, elasto-plasticity (von Mises) and three viscoplastic models. Not a port of mpmxdem, and not compared with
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

- **Frame**: solved in the centre-of-mass frame (±100 m/s). The shocked material is then at rest on the grid. In the frame
  of the target it crosses cells while stressed, and the cell-crossing error of the linear shape functions makes the
  plastic strain up to 3 times too high. The analysis script converts back to the frame of the target.
- **Uniaxial strain**: [`slip_walls`](../User/NumericalScheme/index.md#grid-boundary-conditions) on the four sides.
- **Artificial viscosity**: [`artificial_viscosity`](../User/NumericalScheme/index.md#artificial-viscosity) with
  `linear: 0.2`. The highest velocity behind the elastic front drops from 114 to 103 m/s (plateau 100 m/s), and the front
  is wider.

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
$\sigma_y (K/2G + 2/3)$ = 0.87 GPa, reached at 21.2 m/s, plateau at half the impact velocity.

<div class="center-table" markdown>

| Model (t = 1.2 µs) | Plateau (m/s) | Plastic strain | Velocity between 4.9 and 5.3 mm (m/s) |
| :--- | ---: | ---: | ---: |
| elastic | 100.2 | 0 | 98.2 |
| elasto-plastic | 100.2 | 0.0140 | 21.4 (elastic precursor) |
| Perzyna | 100.2 | 0.0138 | 26.8 |
| Norton-Bingham | 100.2 | 0.0136 | 28.3 |
| Johnson-Cook | 100.0 | 0.0160 | 9.7 |

</div>

- The elastic case has one front; plasticity splits it into an elastic precursor, at the velocity of the Hugoniot elastic
  limit, and a slower plastic front.
- Viscosity raises the velocity behind the precursor and spreads the plastic front.
- Johnson-Cook has a lower yield stress (A = 90 MPa): weaker precursor.

!!! warning "Remaining noise"

    The velocity oscillates at the impact plane (first cells) and by a few m/s near the fronts. The stress of individual
    material points keeps a noise of about 10 %, which the artificial viscosity does not remove.
