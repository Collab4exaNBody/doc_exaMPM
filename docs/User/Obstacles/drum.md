# **Drum**

## **Description**

A rigid hollow cylinder (side wall only) of radius $R$ and length $L$, starting at $\mathbf{x}_0$ along the unit axis
$\mathbf{a}$, that holds the material points **inside** and turns about its axis at an imposed angular velocity
$\omega$ (right-hand rule about $\mathbf{a}$). It is an exaMPM addition, not an mpmxdem obstacle.

A material point touches it when $0 \le (\mathbf{x}_p - \mathbf{x}_0)\cdot\mathbf{a} \le L$ and

$$
d_n = R - r_p - \tfrac{1}{2}V_p^{1/3} < 0,
$$

with $r_p$ its distance to the axis. The contact frame is $\mathbf{n}$ = towards the axis, $\mathbf{t}_1 = \mathbf{a}
\times \mathbf{n}$ (circumferential) and $\mathbf{t}_2 = \mathbf{a}$ (axial). The [contact law](contact_law.md) is the
same as for the other obstacles, except that the tangential slip uses the velocity of the wall at the contact point,
$\omega\,\mathbf{a} \times R\,\mathbf{u}_r$, so that the friction drags the material points along with the wall.

- The ends are **open**: close them with frictionless walls (`slip_walls` in the `mpm_grid_bc` hook, on node planes) or
  with `Plane` obstacles.
- The drum does not move: only its angle (used by `paraview_obstacles`, whose mesh turns with the drum) follows
  $\omega$. The force printed by `print_obstacles: { driven: true }` is the resultant of the contact forces on the drum.
- `check_proximity` keeps its whole contact history (mpmxdem resets $f_{t2}$ for most obstacles).

## **YAML syntax**

```yaml
input_data:
  - obstacles:
      obstacles: [ "Drum group x y z R length dx dy dz omega" ]

mpm_grid_bc:   # close the ends z = z0 and z = z0 + length (axis along z)
  - slip_walls: { lower: [ -1.0e300 , -1.0e300 , z0 ] , upper: [ 1.0e300 , 1.0e300 , z0 + length ] }
```

The axis $(d_x, d_y, d_z)$ is normalized, $\omega$ is in rad/s.

## **Usage example**

!!! example "Drum of radius 0.5 m and length 0.5 m along z, 2 rad/s counterclockwise seen from +z (rotating_drum)"

    ```yaml
    obstacles: [ "Drum 0 0.55 0.55 0.025 0.5 0.5 0.0 0.0 1.0 2.0" ]
    ```
