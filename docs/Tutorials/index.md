---
icon: material/baby-carriage
---

# Tutorials

The tutorials are the ports of the 3D examples of mpmxdem (`mpm/3D/Examples/*.sim`), plus a Taylor bar impact, a planar impact, a Hertz contact and a rotating drum. Short versions of all of them
run in `ctest`.

## Running an example

Each example is a folder of the exaMPM repository holding its deck, the files the deck reads and a picture:

```
example/
├── empty/                        empty.msp
├── sphere_impacting_structure/   sphere_impacting_structure.msp
├── config_a1/                    config_a1.msp
├── sphere_on_slope/              sphere_on_slope.msp  coordMP.txt  coordPlanes0..4.txt  coordSpheres.txt
├── slope_two_layers/             slope_two_layers.msp coordMP.txt  modifyMP.txt  coordPlanes0..4.txt
├── piles_one/                    piles_one.msp        slope.stl    coordPlanes0..4.txt
├── taylor_bar/                   taylor_bar.msp       taylor_bar_analysis.py
├── planar_impact/                planar_impact.msp    planar_impact_<model>.msp  planar_impact_mfront_<model>.msp
│                                 planar_impact_analysis.py
├── mfront_behaviours/            *.mfront (compiled by the build into src/libBehaviour.so)
├── taylor_bar_mfront/            taylor_bar_mfront.msp
├── sphere_impacting_structure_mfront/   sphere_impacting_structure_mfront.msp
├── slope_two_layers_mfront/      slope_two_layers_mfront.msp  (+ the files of slope_two_layers)
├── hertz_contact_mfront/         hertz_contact_mfront.msp  hertz_contact_analysis.py
└── rotating_drum/                rotating_drum.msp   rotating_drum_soft.msp
```

The folders also hold the `<name>_check.msp` decks of the [regression checks](../Developer/tests.md#regression-checks).

The build copies every folder to `<build>/example/<name>/` (again whenever a file changes) and adds a link
`<build>/example/exaMPM` to the exaMPM wrapper, so that every example runs the same way, in its own folder:

```bash linenums="1"
cd build-exampm/example/piles_one
../exaMPM piles_one.msp                                          # full run
../exaMPM piles_one.msp --set-global-simulation_end_iteration 19 # a few steps, as ctest
```

The decks read their input files from the run directory and write their outputs there (`mpm_paraview/`,
`ExaMPMOutputDir/`), so the sources stay clean.

## Examples

<div class="center-table" markdown>

| Tutorial | mpmxdem example | Features |
| :--- | :--- | :--- |
| [Sphere impacting a structure](sphere_impacting_structure.md) | `sphereImpactingStructure.sim` | free sphere, plane, Mohr-Coulomb |
| [Block sliding on a slope](config_a1.md) | `config#A1.sim` | LeftBiplanar, `move_mp`, `set_k0_stress` |
| [Sphere on a slope](sphere_on_slope.md) | `sphereOnSlope.sim` | Blender slope, Plane2 box, Sphere2 |
| [Slope with two layers](slope_two_layers.md) | `slopeTwoLayers.sim` | `blender_modify_mp`, Hooke + Mohr-Coulomb |
| [Pile in a slope](piles_one.md) | `piles_one.sim` | STL slope, Cylinder, `obstacles_delete_inside` |
| [Taylor bar impact](taylor_bar.md) | — | `von_mises`, `update_deformation`, cylinder of MPs, XYZ output |
| [Planar impact](planar_impact.md) | — | shock, viscoplastic models, artificial viscosity, `slip_walls` |
| [Hertz contact](hertz_contact.md) | mfem-mgis-examples ex9 | rigid sphere driven in velocity, MFront elasticity, comparison with Hertz |
| [Rotating drum](rotating_drum.md) | — | `Drum` obstacle (imposed rotation, friction), Hencky elastic cube (stiff or very soft), `slip_walls` |
| [MFront examples](mfront_examples.md) | — | MFront behaviours through MGIS: duplicates of the examples above |

</div>

<div class="grid cards" markdown>

-   [__Sphere impacting a structure__](sphere_impacting_structure.md)

    ---

    ![sphere_impacting_structure](../images/examples/sphere_impacting_structure.png)

-   [__Block sliding on a slope__](config_a1.md)

    ---

    ![config_a1](../images/examples/config_a1.png)

-   [__Sphere on a slope__](sphere_on_slope.md)

    ---

    ![sphere_on_slope](../images/examples/sphere_on_slope.png)

-   [__Slope with two layers__](slope_two_layers.md)

    ---

    ![slope_two_layers](../images/examples/slope_two_layers.png)

-   [__Pile in a slope__](piles_one.md)

    ---

    ![piles_one](../images/examples/piles_one.png)

-   [__Taylor bar impact__](taylor_bar.md)

    ---

    ![taylor_bar](../images/examples/taylor_bar.png)

-   [__Planar impact__](planar_impact.md)

    ---

    ![planar_impact](../images/examples/planar_impact.png)

-   [__Hertz contact__](hertz_contact.md)

    ---

    ![hertz_contact_mfront](../images/examples/hertz_contact_mfront.png)

-   [__Rotating drum__](rotating_drum.md)

    ---

    ![rotating_drum](../images/examples/rotating_drum.gif)

</div>

The pictures are made with ParaView, see [Example images](../User/Outputs/visualization.md#example-images), except those of the Hertz contact (matplotlib, `hertz_contact_analysis.py`). The rotating drum also has an animation
(ParaView frames assembled by ImageMagick).

!!! note "Not ported"

    `slopeSoftLayer.sim` is not ported: its only obstacle line is invalid (mpmxdem ignores it) and the format of its
    `coordBoundaries.txt` file is not documented.

!!! info "Running the mpmxdem originals"

    The Blender examples use the `nstep` command, which mpmxdem 3D rejects at startup: they do not run as is in
    mpmxdem. exaMPM translates `nstep 300000` into `simulation_end_iteration: 299999`.
