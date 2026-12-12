---
icon: material/flask-outline
---

# MFront examples

Duplicates of other examples in which the constitutive model is an [MFront behaviour](../User/ConstitutiveModels/mfront.md),
called through MGIS by the `mfront` operator. They need exaMPM built with MGIS and `mfront`
(see [Installation](../BuildInstall/cmake_installation.md#mfront-and-mgis-optional)); otherwise they are not tested.

<div class="center-table" markdown>

| Example | Original | Behaviour(s) | What it shows |
| :--- | :--- | :--- | :--- |
| `taylor_bar_mfront` | [Taylor bar](taylor_bar.md) | `LogarithmicJ2Plasticity` | finite strain MFront law = `von_mises` |
| `planar_impact_mfront.msp` (variant) | [Planar impact](planar_impact.md) | `LogarithmicJ2Plasticity` | same, to round-off |
| `planar_impact_mfront_small_strain.msp` (variant) | [Planar impact](planar_impact.md) | `J2Plasticity` | small strain MFront law |
| `planar_impact_mfront_<model>.msp` (4 variants) | [Planar impact](planar_impact.md) | `LogarithmicJ2Plasticity`, `PerzynaViscoplasticity`, `NortonBinghamViscoplasticity`, `JohnsonCookViscoplasticity` | the elastic and viscoplastic models, equal to the native operators to round-off ([below](#planar-impact)) |
| `sphere_impacting_structure_mfront` | [Sphere impacting a structure](sphere_impacting_structure.md) | `MohrCoulombAbboSloan` | a law that exaMPM does not have |
| `slope_two_layers_mfront` | [Slope with two layers](slope_two_layers.md) | `Elasticity`, `MohrCoulombAbboSloan` | two behaviours of one library, one per group |
| `hertz_contact_mfront` | mfem-mgis-examples ex9 (own page: [Hertz contact](hertz_contact.md)) | `Elasticity` | comparison with Hertz theory |

</div>

## Behaviours

The behaviours are in `example/mfront_behaviours/`. The build compiles them all into one library,
`<build>/example/mfront_behaviours/src/libBehaviour.so`, which the decks read from their run folder as
`../mfront_behaviours/src/libBehaviour.so`. By hand:

```bash linenums="1"
export PATH=${TFEL_INSTALL_DIR}/bin:$PATH LD_LIBRARY_PATH=${TFEL_INSTALL_DIR}/lib:$LD_LIBRARY_PATH
cd example/mfront_behaviours && mfront --obuild --interface=generic *.mfront
```

=== "LogarithmicJ2Plasticity"

    ```cpp linenums="1"
    --8<-- "docs/files/LogarithmicJ2Plasticity.mfront"
    ```

=== "PerzynaViscoplasticity"

    ```cpp linenums="1"
    --8<-- "docs/files/PerzynaViscoplasticity.mfront"
    ```

=== "NortonBinghamViscoplasticity"

    ```cpp linenums="1"
    --8<-- "docs/files/NortonBinghamViscoplasticity.mfront"
    ```

=== "JohnsonCookViscoplasticity"

    ```cpp linenums="1"
    --8<-- "docs/files/JohnsonCookViscoplasticity.mfront"
    ```

=== "J2Plasticity"

    ```cpp linenums="1"
    --8<-- "docs/files/J2Plasticity.mfront"
    ```

=== "Elasticity"

    ```cpp linenums="1"
    --8<-- "docs/files/Elasticity.mfront"
    ```

=== "MohrCoulombAbboSloan"

    ```cpp linenums="1"
    --8<-- "docs/files/MohrCoulombAbboSloan.mfront"
    ```

## Running

The TFEL libraries must be on the library path (the tests set it):

```bash linenums="1"
export LD_LIBRARY_PATH=${TFEL_INSTALL_DIR}/lib:$LD_LIBRARY_PATH
cd build-exampm/example/taylor_bar_mfront && ../exaMPM taylor_bar_mfront.msp --omp_num_threads 8
ctest --test-dir build-exampm -R mfront       # short runs of all the MFront examples
```

## Taylor bar

`taylor_bar_mfront.msp` is `taylor_bar.msp` with the `von_mises` operator replaced by:

```yaml linenums="1"
mpm_constitutive_model:
  - mfront:
      group: 0
      library: ../mfront_behaviours/src/libBehaviour.so
      behaviour: LogarithmicJ2Plasticity
      material_properties: { YoungModulus: 117.0e9, PoissonRatio: 0.35, YieldStrength: 400.0e6, HardeningSlope: 100.09e6 }
```

`LogarithmicJ2Plasticity` is a J2 law with linear hardening written with the `IsotropicPlasticMisesFlow` DSL and
`@StrainMeasure Hencky`: in the logarithmic strain framework it is the same model as `von_mises` for an isotropic
material. The full run (7000 steps, 143k material points, 8 threads: 5 min) gives

<figure markdown="span">
  ![taylor_bar_mfront](../images/examples/taylor_bar_mfront.png){ width="800" }
  <figcaption>taylor_bar_mfront at 70 µs, final positions of the material points</figcaption>
</figure>

<div class="center-table" markdown>

| Operator | $L_1 / L_0$ | $D_1 / D_0$ | Undeformed length / $L_0$ |
| :--- | :---: | :---: | :---: |
| `von_mises` | 0.753 | 1.87 | |
| `mfront` (`LogarithmicJ2Plasticity`) | 0.7529 | 1.873 | 0.402 |

</div>

The two runs differ by round-off from the first step (the MFront law is solved by Newton iterations, `von_mises` in
closed form); the contacts amplify it, so the ctest of each example has its own reference values. On the planar
impact, which has no such amplification, the two operators agree to $2\times10^{-13}$ after 100 plastic steps.

## Planar impact

Each of the five models of the [planar impact](planar_impact.md) has an MFront duplicate, a variant deck given after
`planar_impact.msp`:

<div class="center-table" markdown>

| exaMPM operator | Variant deck | MFront behaviour | DSL |
| :--- | :--- | :--- | :--- |
| `von_mises` with an unreachable yield stress (elastic) | `planar_impact_mfront_elastic.msp` | `LogarithmicJ2Plasticity` with `YieldStrength: 1e15` | `IsotropicPlasticMisesFlow` |
| `von_mises` | `planar_impact_mfront.msp` | `LogarithmicJ2Plasticity` | `IsotropicPlasticMisesFlow` |
| `perzyna` | `planar_impact_mfront_perzyna.msp` | `PerzynaViscoplasticity` | `IsotropicStrainHardeningMisesCreep` |
| `norton_bingham` | `planar_impact_mfront_norton_bingham.msp` | `NortonBinghamViscoplasticity` | `IsotropicStrainHardeningMisesCreep` |
| `johnson_cook` | `planar_impact_mfront_johnson_cook.msp` | `JohnsonCookViscoplasticity` | `Implicit` |

</div>

All of them use `@StrainMeasure Hencky` and `@Theta 1`. In the logarithmic strain framework, they solve the same
backward Euler equations as the native operators:

- **Perzyna**: $\sigma_{eq} - \sigma_0 - H p = \eta\, \dot p$.
- **Norton-Bingham**: $\dot p = \dot p_0 \langle (\sigma_{eq} - \sigma_0 - H p) / D \rangle^n$.
- **Johnson-Cook**: $\sigma_{eq} = (A + B p^n)\,(1 + C \ln \max(\dot p / \dot p_0, 1))\,(1 - T_h^m)$. The homologous
  temperature $T_h$ is taken at the beginning of the step. The adiabatic heating
  $\beta\, \sigma_{eq}\, \Delta p / (\rho_0 c_p)$ is kept in the internal state variable `TemperatureRise`. The initial
  temperature is the `temperature` slot of the `mfront` operator.

=== "Elastic"

    ```yaml
    --8<-- "docs/files/planar_impact_mfront_elastic.msp"
    ```

=== "Perzyna"

    ```yaml
    --8<-- "docs/files/planar_impact_mfront_perzyna.msp"
    ```

=== "Norton-Bingham"

    ```yaml
    --8<-- "docs/files/planar_impact_mfront_norton_bingham.msp"
    ```

=== "Johnson-Cook"

    ```yaml
    --8<-- "docs/files/planar_impact_mfront_johnson_cook.msp"
    ```

Each variant runs in its own folder, as the native ones. Then `planar_impact_analysis.py --mfront` draws the MFront
profiles in a second column:

```bash linenums="1"
export LD_LIBRARY_PATH=${TFEL_INSTALL_DIR}/lib:$LD_LIBRARY_PATH
cd build-exampm/example/planar_impact
for v in mfront mfront_elastic mfront_perzyna mfront_norton_bingham mfront_johnson_cook; do
  mkdir -p $v && (cd $v && ../../exaMPM ../planar_impact.msp ../planar_impact_$v.msp --omp_num_threads 8)
done
python3 planar_impact_analysis.py --mfront --out planar_impact_mfront.png   # after the native runs
```

<figure markdown="span">
  ![planar_impact_mfront_render](../images/examples/planar_impact_mfront_render.png){ width="1000" }
  <figcaption>planar_impact_mfront.msp (MFront LogarithmicJ2Plasticity): mean stress. The shock (about 6.5 GPa) runs from
  the rigid wall to the free face; at 1.6 µs the release wave comes back from the free face.</figcaption>
</figure>

The build links `<build>/example/planar_impact/mfront_behaviours` to the behaviour folder, so the decks'
`../mfront_behaviours/src/libBehaviour.so` path also holds in these subfolders. Each run takes about 1 minute on 8
threads.

<figure markdown="span">
  ![planar_impact_mfront](../images/examples/planar_impact_mfront.png){ width="1000" }
  <figcaption>Velocity profiles: exaMPM operators (left) and MFront behaviours (right)</figcaption>
</figure>

The two columns are the same. At 1.6 µs, the largest velocity difference between a native run and its MFront duplicate
is between $2\times10^{-9}$ and $2\times10^{-8}$ m/s. The values of the 100 step regression checks agree to
$4\times10^{-13}$ (relative).

!!! tip "Writing the Johnson-Cook law"

    Two pitfalls, both fixed in `JohnsonCookViscoplasticity.mfront`:

    - MFront inlines the `@Predictor` block in `integrate()`: a `return true` there skips the whole integration, and the
      stress is never updated.
    - Newton iterations from $\Delta p = 0$ diverge, because of $\ln \Delta p$ and the infinite slope of $p^n$ at 0. The
      predictor first solves the scalar radial return with the bracketing solver of the `johnson_cook` operator. Newton
      then starts from that solution.

## Sphere impacting a structure

`sphere_impacting_structure_mfront.msp` replaces mpmxdem's Mohr-Coulomb model by the Mohr-Coulomb law of the TFEL
documentation (T. Nagel), with the Abbo-Sloan smoothing of the corners of the yield surface (transition Lode angle)
and of its apex (tension cut-off parameter):

```yaml linenums="1"
mpm_constitutive_model:
  - mfront:
      group: 0
      library: ../mfront_behaviours/src/libBehaviour.so
      behaviour: MohrCoulombAbboSloan
      # TensionCutOffParameter: apex rounding, 0.25 c / tan(phi)
      material_properties: { YoungModulus: 8.0e6, PoissonRatio: 0.42, Cohesion: 1.0e4, FrictionAngle: 40.107,
                             DilatancyAngle: 2.8648, TransitionAngle: 29.0, TensionCutOffParameter: 2.97e3 }
```

The angles are in degrees (mpmxdem: radians, 0.7 rad = 40.1°, 0.05 rad = 2.86°).

<figure markdown="span">
  ![sphere_impacting_structure_mfront](../images/examples/sphere_impacting_structure_mfront.png){ width="900" }
  <figcaption>t = 0.5 s, cut through the plane of the sphere: mpmxdem's Mohr-Coulomb (left), MFront's (right)</figcaption>
</figure>

Full runs (50000 steps, 57000 material points, 8 threads: 9 min with `mohr_coulomb`, 10 min with `mfront`):

<div class="center-table" markdown>

| At t = 0.5 s | `mohr_coulomb` | `mfront` (`MohrCoulombAbboSloan`) |
| :--- | ---: | ---: |
| sphere position x, y (m) | 3.526, 0.886 | 3.512, 0.888 |
| sphere velocity vx, vy (m/s) | -0.334, -0.327 | -0.355, -0.223 |
| MP-obstacle contacts | 1365 | 1813 |
| kinetic energy of the MPs (J) | 1.36 | 2.03 |
| mean pressure (Pa) | 3104 | 2961 |

</div>

The sphere digs into the top of the block and pushes a wedge of material, then moves back; the crater and the
block shape are close. The MFront material is stiffer in shear (standard Hooke law) and its yield surface is
smoothed, so the block rebounds more. At the impact, the local Newton of the MFront law fails on a few material
points: the `mfront` operator integrates them in substeps (`max_substeps`), without which the run stops at
t ≈ 0.15 s.

## Slope with two layers

`slope_two_layers_mfront.msp` uses two `mfront` operators on the same library, one per material point group:

```yaml linenums="1"
mpm_constitutive_model:
  - mfront:
      group: 0
      library: ../mfront_behaviours/src/libBehaviour.so
      behaviour: Elasticity
      material_properties: { YoungModulus: 200.0e8, PoissonRatio: 0.42 }
  - mfront:
      group: 1
      library: ../mfront_behaviours/src/libBehaviour.so
      behaviour: MohrCoulombAbboSloan
      material_properties: { YoungModulus: 70.0e6, PoissonRatio: 0.42, Cohesion: 5.0e1, FrictionAngle: 28.648,
                             DilatancyAngle: 2.8648, TransitionAngle: 29.0, TensionCutOffParameter: 22.9 }
```

The other files (Blender coordinates) are copies of those of `slope_two_layers`.

!!! info "Elasticity of the mpmxdem models"

    MFront behaviours use the standard Hooke law, with a shear stress $2G\,\varepsilon_{ij}$; `hooke_elasticity` and
    `mohr_coulomb` keep mpmxdem's $G\,\varepsilon_{ij}$. With the same $E$ and $\nu$, the MFront materials are stiffer
    in shear than the original ones: the duplicates are not expected to give the same results as the originals.
