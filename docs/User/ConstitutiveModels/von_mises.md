# **Von Mises (finite strain J2)**

## **Description**

Finite strain elasto-plasticity for metals: Hencky (logarithmic) elasticity, von Mises yield with linear isotropic
hardening, and the exponential map return of Simo (1992), as in de Souza Neto, Perić & Owen (2008), box 14.3 (see
[References](../../References/index.md#finite-strain-plasticity)). It is not part of mpmxdem.

The state is the elastic left Cauchy-Green tensor $b^e = F^e F^{e\,T}$ (`mp_be`) and the equivalent plastic strain
$\bar\varepsilon_p$ (`mp_eps_p`). The update is objective by construction: no stress rate is needed.

1. **Elastic predictor**, with $\Delta F = I + \Delta t\,L$ and $L = \sum_I \mathbf{v}_I \otimes \nabla N_I$ the
   velocity gradient (nodes heavier than `tolmass`):

    $$
    b^e_{tr} = \Delta F\, b^e\, \Delta F^T = \sum_i \lambda_i\, \mathbf{n}_i \otimes \mathbf{n}_i,
    \qquad \varepsilon_i = \tfrac{1}{2} \ln \lambda_i, \qquad \varepsilon_v = \sum_i \varepsilon_i .
    $$

2. **Radial return** on the deviatoric Kirchhoff stress $s_i = 2G\,(\varepsilon_i - \varepsilon_v/3)$, with
   $q = \sqrt{\tfrac{3}{2}\sum_i s_i^2}$. If $f = q - (\sigma_y + H\,\bar\varepsilon_p) > 0$:

    $$
    \Delta\gamma = \frac{f}{3G + H}, \qquad s_i \leftarrow \left(1 - \frac{3G\,\Delta\gamma}{q}\right) s_i,
    \qquad \bar\varepsilon_p \leftarrow \bar\varepsilon_p + \Delta\gamma .
    $$

3. **Cauchy stress** and new elastic state, with $J = e^{\varepsilon_v}$ and
   $\varepsilon^e_i = s_i / 2G + \varepsilon_v / 3$:

    $$
    \sigma = \sum_i \frac{K \varepsilon_v + s_i}{J}\, \mathbf{n}_i \otimes \mathbf{n}_i, \qquad
    b^e = \sum_i e^{2 \varepsilon^e_i}\, \mathbf{n}_i \otimes \mathbf{n}_i .
    $$

`mp_strain` receives the **elastic logarithmic strain** $\sum_i \varepsilon^e_i\, \mathbf{n}_i \otimes \mathbf{n}_i$
(not the total strain, unlike the small strain models). The run aborts if a material point is inverted
($b^e_{tr}$ not positive definite): reduce `dt`.

## **YAML syntax**

```yaml
von_mises:
  group: VALUE          # MP group, -1 for all
  young: VALUE          # Young modulus E (Pa)
  poisson: VALUE        # Poisson ratio nu
  yield_stress: VALUE   # initial yield stress (Pa)
  hardening: VALUE      # linear isotropic hardening modulus H (Pa)

mpm_kinematics: update_deformation   # volume from det(F)
```

<div class="center-table" markdown>

| Parameter | Units | Default |
| :--- | :---: | ---: |
| `group` | — | `-1` |
| `young` | Pa | required |
| `poisson` | — | required |
| `yield_stress` | Pa | required |
| `hardening` | Pa | `0` |

</div>

From a tangent modulus $E_t$ of the uniaxial curve, $H = E\,E_t / (E - E_t)$.

!!! warning "Kinematics"

    Use `von_mises` with `mpm_kinematics: update_deformation` (see
    [Numerical Scheme](../NumericalScheme/index.md#kinematics)). The default `update_volume` would leave the volume of
    the material points constant.

## **Usage example**

!!! example "Copper bar (taylor_bar)"

    ```yaml
    mpm_constitutive_model:
      - von_mises: { group: 0, young: 117.0e9, poisson: 0.35, yield_stress: 400.0e6, hardening: 100.09e6 }

    mpm_kinematics: update_deformation
    ```
