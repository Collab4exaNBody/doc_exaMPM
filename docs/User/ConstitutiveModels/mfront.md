# **MFront behaviours (MGIS)**

## **Description**

The operator `mfront` calls any behaviour written with [MFront](https://thelfer.github.io/tfel/web/index.html)
(TFEL code generator) and compiled with its `generic` interface, through
[MGIS](https://thelfer.github.io/mgis/web/index.html) (MFrontGenericInterfaceSupport). The MFront gallery and the
behaviour bricks (`StandardElastoViscoPlasticity`, Mohr-Coulomb, Drucker-Prager, Chaboche, damage, ...) become
available without writing exaMPM code.

At each step, for every material point of its group, the operator builds the MGIS data of the point (gradients at the
beginning and at the end of the step, stress, internal state variables, material properties, external state
variables, mass density), calls the behaviour integration and stores the results back in the material point fields.
The integration runs on the CPU (OpenMP), point by point, without computing the tangent operator.

!!! info "Optional"

    The `mfront` operator exists only if exaMPM was built with MGIS
    (see [Installation](../../BuildInstall/cmake_installation.md#mfront-and-mgis-optional)).

## **Small and finite strain**

The kind of behaviour is read from the library, nothing to declare in the deck:

<div class="center-table" markdown>

| | Small strain behaviour | Finite strain behaviour |
| :--- | :--- | :--- |
| MFront | `STANDARDSTRAINBASEDBEHAVIOUR` | `STANDARDFINITESTRAINBEHAVIOUR` (e.g. `@StrainMeasure Hencky`) |
| Gradient at $t_n$ | $\varepsilon_n$ = `mp_strain` | $\mathbf{F}_n$ = `mp_F` |
| Gradient at $t_{n+1}$ | $\varepsilon_n + \operatorname{sym}(\mathbf{L})\,\Delta t$ | $(\mathbf{I} + \Delta t\,\mathbf{L})\,\mathbf{F}_n$ |
| Stress | $\sigma$ → `mp_stress` | Cauchy stress → `mp_stress` |
| Kinematics | `update_volume` or `update_deformation` | `update_deformation` (required) |
| Rotations | optional Jaumann rotation of strain and stress (`objective_rate: true`) | objective |

</div>

The internal state variables are stored in the material point field `mp_isv` (24 doubles, in the MFront order and
conventions). A behaviour with more internal state variables is refused (raise `c_mfront_max_isv` in
`include/exaMPM/mfront_state.h`). If the behaviour has an `EquivalentPlasticStrain`, it is also copied to `mp_eps_p`,
which the outputs can show. Tensorial internal state variables are not rotated for small strain behaviours.

## **YAML syntax**

```yaml
mfront:
  group: VALUE                    # MP group, -1 for all
  library: PATH                   # library built by mfront --obuild --interface=generic
  behaviour: NAME                 # @Behaviour name
  material_properties: { NAME: VALUE, ... }       # every material property of the behaviour, by name
  parameters: { NAME: VALUE, ... }                # optional: parameters to change
  temperature: VALUE              # Temperature (K), default 293.15, plus mp_temp_rise
  external_state_variables: { NAME: VALUE, ... }  # constant values of the other external state variables
  objective_rate: BOOL            # small strain only: Jaumann rotation first, default false
  max_substeps: VALUE             # retry a failed integration in 2, 4, ... substeps, default 16 (1: never)
```

- **Material properties** are given by their MFront external name (glossary or entry name). List them with
  `mfront-query --material-properties MyBehaviour.mfront`. A missing or unknown name stops the run with a message.
- **Parameters** (`@Parameter`) are global to the library: they apply to every `mfront` operator using the behaviour.
- **External state variables**: `Temperature` is set from `temperature` + `mp_temp_rise`; any other one must be
  given in `external_state_variables`.
- The **mass density** passed to the behaviour is `mp_density`.

If the integration fails on a material point (no convergence of the local Newton, e.g. a Mohr-Coulomb law near its
apex at an impact), it is retried in 2, 4, ... up to `max_substeps` substeps, the gradient being interpolated linearly
over the step. The run stops if it still fails (reduce $\Delta t$); the MFront error message is printed.

## **Workflow**

1. Write or take a behaviour, e.g. from the MFront gallery:

    ```cpp
    @DSL IsotropicPlasticMisesFlow;
    @Behaviour LogarithmicJ2Plasticity;
    @StrainMeasure Hencky;       // finite strain, logarithmic strain framework
    @Epsilon 1.e-14;
    @MaterialProperty stress s0;
    s0.setGlossaryName("YieldStress");
    @MaterialProperty stress H;
    H.setEntryName("HardeningSlope");
    @FlowRule {
      f = seq - H * p - s0;
      df_dseq = 1;
      df_dp = -H;
    }
    ```

2. Compile it (TFEL's `bin` on the `PATH`, `mfront` calls `tfel-config`):

    ```bash
    mfront --obuild --interface=generic LogarithmicJ2Plasticity.mfront   # -> src/libBehaviour.so
    ```

3. Use it in the deck:

    ```yaml
    mpm_constitutive_model:
      - mfront:
          library: src/libBehaviour.so
          behaviour: LogarithmicJ2Plasticity
          material_properties: { YoungModulus: 117.0e9, PoissonRatio: 0.35, YieldStrength: 400.0e6, HardeningSlope: 100.09e6 }
    mpm_kinematics: update_deformation
    ```

4. Run with the TFEL libraries on the library path:

    ```bash
    export LD_LIBRARY_PATH=<tfel install>/lib:$LD_LIBRARY_PATH
    ../exaMPM my_deck.msp
    ```

!!! warning "Glossary aliases"

    MGIS gives the glossary name of a material property, which can differ from the one in the `.mfront` file:
    `YieldStress` is called `YieldStrength` in the deck. The `mfront` operator prints the behaviour it loaded and
    lists the expected names when one is missing.

## **Behaviours of the examples**

`example/mfront_behaviours/` holds the behaviours used by the examples. The build compiles them into
`<build>/example/mfront_behaviours/src/libBehaviour.so`, which the decks read as
`../mfront_behaviours/src/libBehaviour.so`.

<div class="center-table" markdown>

| Behaviour | Kind | Material properties | Used by |
| :--- | :--- | :--- | :--- |
| `LogarithmicJ2Plasticity` | finite strain J2, linear hardening (= `von_mises`) | `YoungModulus`, `PoissonRatio`, `YieldStrength`, `HardeningSlope` | `taylor_bar_mfront`, `planar_impact_mfront` |
| `J2Plasticity` | small strain J2, linear hardening | same | `planar_impact_mfront_small_strain` |
| `Elasticity` | small strain linear elasticity | `YoungModulus`, `PoissonRatio` | `slope_two_layers_mfront` |
| `MohrCoulombAbboSloan` | small strain Mohr-Coulomb, Abbo-Sloan smoothing (T. Nagel, TFEL documentation) | `YoungModulus`, `PoissonRatio`, `Cohesion`, `FrictionAngle`, `DilatancyAngle`, `TransitionAngle`, `TensionCutOffParameter` (angles in degrees) | `sphere_impacting_structure_mfront`, `slope_two_layers_mfront` |

</div>

See the [MFront tutorials](../../Tutorials/mfront_examples.md).

## **Verification**

- `LogarithmicJ2Plasticity` (Hencky strain measure, logarithmic strain framework of Miehe, Apel & Lambrecht) is the
  same model as `von_mises` for isotropic materials: on the planar impact, the two operators agree to
  $2\times10^{-13}$ (relative) after 100 steps in the plastic regime, and give the same state after the full
  8000 steps, at the same cost.
- In small strain, the elastic `J2Plasticity` reproduces `hooke_elasticity` to $10^{-15}$ on the planar impact
  (uniaxial strain).

!!! info "Shear convention of the mpmxdem models"

    `hooke_elasticity` and the elastic predictor of `mohr_coulomb` keep mpmxdem's shear stress $G\,\varepsilon_{ij}$,
    half the usual $2G\,\varepsilon_{ij}$ (see [Hooke](hooke_elasticity.md)). MFront behaviours use the standard
    Hooke law: in shear, an MFront elasticity is twice as stiff as `hooke_elasticity` with the same $E$ and $\nu$.

## **Limitations**

- CPU only: with `--nogpu false`, the other operators run on the GPU and `mfront` on the CPU (managed memory).
- No MPI yet (as the rest of exaMPM); `mp_isv` follows the material points, so it is ready for migration.
- Isotropic use only: no rotation matrix is given for orthotropic behaviours.
- Behaviours with tensorial external state variables, cohesive zone models and generic (non standard) behaviours
  are refused.
