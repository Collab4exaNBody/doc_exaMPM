# **Linear Perzyna (viscoplastic)**

## **Description**

The kinematics, the elasticity and the state (`mp_be`, `mp_eps_p`) are those of [`von_mises`](von_mises.md): only the
plastic strain increment $\Delta\gamma$ of the radial return changes. Use it with `mpm_kinematics: update_deformation`.

The plastic strain rate is proportional to the overstress, with $q$ the von Mises (Kirchhoff) stress and $\eta$ the
viscosity:

$$
\dot{\bar\varepsilon}_p = \frac{\langle q - (\sigma_y + H \bar\varepsilon_p) \rangle}{\eta} .
$$

Backward Euler gives a closed form, with $f$ the trial overstress:

$$
\Delta\gamma = \frac{f}{3G + H + \eta / \Delta t} .
$$

$\eta = 0$ gives `von_mises`.

## **YAML syntax**

```yaml
perzyna:
  group: VALUE          # MP group, -1 for all
  young: VALUE          # Young modulus E (Pa)
  poisson: VALUE        # Poisson ratio nu
  yield_stress: VALUE   # initial yield stress (Pa)
  hardening: VALUE      # linear isotropic hardening modulus H (Pa), default 0
  viscosity: VALUE      # eta (Pa s)
```

!!! example "Copper (planar_impact)"

    ```yaml
    mpm_constitutive_model:
      - perzyna: { young: 117.0e9, poisson: 0.35, yield_stress: 400.0e6, hardening: 100.09e6, viscosity: 2.0e3 }
    mpm_kinematics: update_deformation
    ```
