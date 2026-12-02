# **Norton-Bingham (viscoplastic)**

## **Description**

The kinematics, the elasticity and the state (`mp_be`, `mp_eps_p`) are those of [`von_mises`](von_mises.md): only the
plastic strain increment $\Delta\gamma$ of the radial return changes. Use it with `mpm_kinematics: update_deformation`.

No flow below the yield stress, Norton power law of the overstress above:

$$
\dot{\bar\varepsilon}_p = \dot\varepsilon_0
\left( \frac{\langle q - (\sigma_y + H \bar\varepsilon_p) \rangle}{D} \right)^n .
$$

The backward Euler equation is solved by local iterations (Ridders' method). $n = 1$ is the Bingham model, equal to
[`perzyna`](perzyna.md) with $\eta = D / \dot\varepsilon_0$.

## **YAML syntax**

```yaml
norton_bingham:
  group: VALUE          # MP group, -1 for all
  young: VALUE          # Young modulus E (Pa)
  poisson: VALUE        # Poisson ratio nu
  yield_stress: VALUE   # initial yield stress (Pa)
  hardening: VALUE      # linear isotropic hardening modulus H (Pa), default 0
  drag: VALUE           # drag stress D (Pa)
  exponent: VALUE       # n, default 1
  rate0: VALUE          # reference strain rate (1/s), default 1
```

!!! example "Copper (planar_impact)"

    ```yaml
    mpm_constitutive_model:
      - norton_bingham: { young: 117.0e9, poisson: 0.35, yield_stress: 400.0e6, hardening: 100.09e6, drag: 200.0e6, exponent: 2.0, rate0: 1.0e5 }
    mpm_kinematics: update_deformation
    ```
