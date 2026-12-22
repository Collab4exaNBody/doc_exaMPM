---
icon: material/eye-outline
---

# Visualization

## ParaView

The output files are made for [ParaView](https://www.paraview.org/) (`sudo apt install paraview`):

1. *File > Open* `mpm_paraview/mpm_..pvtp` (the time series is grouped) and `mpm_paraview/obstacles_..vtk`;
2. color the material points by `type`, `mp_mass`, `mp_vol`, or a component of `mp_stress` / `mp_strain` (the
   fields written by default);
3. to see the material points as cubes, apply a *Glyph* filter (*Box*, scale `mp_vol`^(1/3)) or render the
   points as *Point Gaussian*.

## OVITO

Set `mpm_xyz_output: mpm_write_xyz` (see [XYZ files](index.md#xyz-files-ovito)) and open `mpm_xyz/mpm_*.xyz` as a file
sequence in [OVITO](https://www.ovito.org/). The equivalent plastic strain `mp_eps_p` is written by default.

## Example images

The pictures of the [tutorials](../../Tutorials/index.md) are rendered off screen with `pvbatch` (ParaView) and the
script `scripts/render_example.py` of this documentation repository:

```bash linenums="1"
pvbatch scripts/render_example.py <run dir> <step> <out.png> <MP radius> <color> [azimuth elevation zoom pad]
```

- `<run dir>` holds the `mpm_paraview/` folder of a run, `<step>` is a step with an output (a multiple of
  `mpm_vtk_period`). The script stops with the list of available steps when the file does not exist.
- `<MP radius>`: half the `size` of the material points of the deck.
- `<color>`: `pressure` (mean stress $-\operatorname{tr}\sigma/3$, scale clipped at the 98th percentile), `height` (y),
  `type` (group 0 beige, group 1 red) or `eps_p` (`mp_eps_p`, clipped as `pressure`; the field must be written).
- The camera looks at the material points (bounds enlarged by `pad` metres), turned by `azimuth` and `elevation`
  degrees; obstacles are drawn semi-transparent.

The tutorial pictures come from longer runs than the tests, in the build tree:

```bash linenums="1"
cd build-exampm/example/piles_one
../exaMPM piles_one.msp --omp_num_threads 4 --set-global-simulation_end_iteration 29999 \
          --set-global-mpm_vtk_period 3000
pvbatch ${DOC_EXAMPM_DIR}/scripts/render_example.py . 27000 piles_one.png 0.07 height 35 25 1.0 0.3
```

<div class="center-table" markdown>

| Example | Steps run | Rendered step | MP radius | Color | Camera (az el zoom pad) |
| :--- | ---: | ---: | ---: | :--- | :--- |
| `sphere_impacting_structure` | 30000 | 24000 | 0.012 | `pressure` | 35 25 1.0 0.5 |
| `config_a1` | 10000 (full) | 9000 | 0.006 | `pressure` | 0 12 1.0 0.3 |
| `sphere_on_slope` | 30000 | 27000 | 0.07 | `height` | 35 25 1.0 0.3 |
| `slope_two_layers` | 30000 | 27000 | 0.07 | `type` | 35 25 1.0 0.3 |
| `piles_one` | 30000 | 27000 | 0.07 | `height` | 35 25 1.0 0.3 |
| `taylor_bar` | 7000 (full) | 7000 | 0.00012 | `eps_p` | 30 15 1.0 0.001 |

</div>

The planar impact sample is 150 times longer than wide. Its picture uses two other scripts:
`render_planar_impact.py` draws a side view (one box per material point, cross-section enlarged 6 times, colour = mean
stress), and `compose_planar_impact.py` stacks several times:

```bash linenums="1"
cd build-exampm/example/planar_impact
mkdir -p mfront_vtk && cd mfront_vtk
printf 'mpm_vtk_output: mpm_write_paraview\n' > vtk_on.msp
../../exaMPM ../planar_impact.msp ../planar_impact_mfront.msp vtk_on.msp --omp_num_threads 8 \
          --set-global-mpm_vtk_period 2000 --set-global-simulation_end_iteration 8000
pvbatch ${DOC_EXAMPM_DIR}/scripts/render_planar_impact.py mpm_paraview pi 2000 4000 6000 8000
python3 ${DOC_EXAMPM_DIR}/scripts/compose_planar_impact.py pi planar_impact_mfront_render.png \
        "Planar impact, copper on a rigid wall at 200 m/s: MFront LogarithmicJ2Plasticity (mfront operator)" 2000 4000 6000 8000
```

The rotating drum picture and animation use `render_rotating_drum.py` (one frame per output step: material points
coloured by the von Mises stress, drum with its edges, which turn with it), then ImageMagick:

```bash linenums="1"
cd build-exampm/example/rotating_drum
../exaMPM rotating_drum.msp --omp_num_threads 4      # 80000 steps, outputs every 1000
pvbatch ${DOC_EXAMPM_DIR}/scripts/render_rotating_drum.py . frames 1000
cd frames
montage frame_000000000.png frame_000008000.png frame_000014000.png frame_000020000.png \
        -tile 2x2 -geometry 400x400+4+4 -background white rotating_drum.png
convert -delay 5 -loop 0 frame_*.png -resize 400x400 -layers Optimize -colors 128 rotating_drum.gif   # real time
```

Very soft variant (run in a subfolder, outputs every 250 steps of 2·10⁻⁴ s), picture cropped on the cube:

```bash linenums="1"
mkdir -p soft && cd soft && cp ../rotating_drum*.msp .
../../exaMPM rotating_drum.msp rotating_drum_soft.msp --omp_num_threads 4
pvbatch ${DOC_EXAMPM_DIR}/scripts/render_rotating_drum.py . frames 250 --dt 2e-4 --vmax 5000 \
        --title "very soft cube, E = 30 kPa"
cd frames
montage -pointsize 18 -label 't = 0.70 s (dragged up)' frame_000003500.png \
        -label 't = 1.05 s (landing)' frame_000005250.png -label 't = 1.15 s (sheared)' frame_000005750.png \
        -label 't = 1.25 s (rebound)' frame_000006250.png \
        -crop 440x440+100+195 -tile 2x2 -geometry 400x400+4+4 -background white -depth 8 rotating_drum_soft.png
convert -delay 5 -loop 0 frame_*.png -resize 400x400 -layers Optimize -colors 128 rotating_drum_soft.gif
```

For `taylor_bar`, pass an extra deck that writes the ParaView files with `mp_eps_p`, also at the end of the run:

```yaml
mpm_vtk_output: mpm_write_paraview
mpm_write_paraview:
  - timestep_file: "mpm_paraview/mpm_%09d"
  - write_paraview:
      binary_mode: true
      write_ghost: false
      write_box: true
      fields: [ "id", "type", "vx", "vy", "vz", "mp_stress", "mp_eps_p" ]
  - paraview_obstacles: { obstacles_vtk_format: "mpm_paraview/obstacles_%09d.vtk" }
+simulation_epilog:
  - mpm_write_paraview
```

The images are stored as 1200 × 750 PNG in `example/<name>/<name>.png` (exaMPM) and `docs/images/examples/`
(this site).

## Blender

Blender cannot read VTK files directly. Two ways to render a simulation in Blender:

- export the data from ParaView (*File > Save Data* as PLY for the material points, *File > Export Scene* as glTF
  for the obstacles) and import it in Blender, then use *Geometry Nodes* (*Instance on Points*) to draw the points;
- or read the `.vtp` files with a Python script inside Blender (e.g. with `meshio`) and update the positions at each
  frame.

!!! warning "Axes"

    exaMPM's vertical axis is y, Blender's is z: swap y and z when importing.
