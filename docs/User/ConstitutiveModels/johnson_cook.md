# **Johnson-Cook (viscoplastic)**

## **Description**

The kinematics, the elasticity and the state (`mp_be`, `mp_eps_p`) are those of [`von_mises`](von_mises.md): only the
plastic strain increment $\Delta\gamma$ of the radial return changes. Use it with `mpm_kinematics: update_deformation`.

The flow stress depends on the plastic strain, its rate and the temperature $T$ (Johnson & Cook, 1983):

$$
q = \left(A + B\,\bar\varepsilon_p^{\,n}\right)
\left(1 + C \ln \max\left(\frac{\dot{\bar\varepsilon}_p}{\dot\varepsilon_0}, 1\right)\right)
\left(1 - \theta^m\right), \qquad
\theta = \frac{T - T_{ref}}{T_{melt} - T_{ref}} \in [0, 1] .
$$

The backward Euler equation is solved by local iterations, with the temperature of the beginning of the step. The plastic
work heats the material point adiabatically: $\rho_0 c_p \dot T = \beta\, q\, \dot{\bar\varepsilon}_p$. The temperature
rise is `mp_temp_rise`. There is no heat conduction and no thermo-elastic heating.

## **YAML syntax**

<div class="center-table" markdown>

| Parameter | Units | Default |
| :--- | :---: | ---: |
| `group` | — | `-1` |
| `young`, `poisson` | Pa, — | required |
| `A` | Pa | required |
| `B` | Pa | `0` |
| `n` | — | `1` |
| `C` | — | `0` |
| `rate0` | 1/s | `1` |
| `m` | — | `1` |
| `reference_temperature`, `initial_temperature` | K | `293` |
| `melting_temperature` | K | no softening |
| `specific_heat` | J/kg/K | `0` (no heating) |
| `taylor_quinney` | — | `0.9` |

</div>

!!! example "OFHC copper (planar_impact)"

    ```yaml
    mpm_constitutive_model:
      - johnson_cook: { young: 117.0e9, poisson: 0.35, A: 90.0e6, B: 292.0e6, n: 0.31, C: 0.025, rate0: 1.0,
                        m: 1.09, reference_temperature: 293., initial_temperature: 293., melting_temperature: 1356., specific_heat: 383. }
    mpm_kinematics: update_deformation
    ```
