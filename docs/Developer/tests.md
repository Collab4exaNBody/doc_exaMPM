---
icon: material/test-tube
---

# Tests

Every example deck is a test, registered in `example/CMakeLists.txt`:

```cmake
add_omp_mpi_test(empty)        # 1 thread, 2 threads (_omp), mpirun -n 2 (_mpi)
add_omp_test(config_a1         # 1 thread, 2 threads (_omp); extra arguments are passed to exaMPM
             --set-global-simulation_end_iteration 99 --set-global-mpm_vtk_period 50)
```

MPM decks use `add_omp_test` (no MPI support yet) with a reduced number of steps, so that the whole suite stays short. Each example is a folder `example/<name>/` holding `<name>.msp` and the files it reads.
It is copied to `<build>/example/<name>/` and its tests run there, so that their outputs stay out of the sources.
`<build>/example/exaMPM` is a link to the exaMPM wrapper, so every example runs the same way:

```bash
cd build-exampm/example/piles_one && ../exaMPM piles_one.msp
```

```bash
ctest --test-dir build-exampm --output-on-failure
ctest --test-dir build-exampm -R Example_ExaMPM_config_a1
```

## Regression checks

When the folder of an example holds `<name>_check.msp`, `ctest` passes it as a second input file
(`exaMPM <name>.msp <name>_check.msp ...`). It overrides `simulation_epilog` to run `check_simulation_state`:

```yaml linenums="1"
simulation_epilog:
  - simulation_state
  - check_simulation_state:
      rtol: 1.0e-6
      reference:
        mp_count: 8740
        active_nodes: 707
        mean_pressure: 1951.5749945305063
        # ...
```

The run aborts if $|v - v_{ref}| > \mathrm{atol} + \mathrm{rtol}\,\max(|v|, |v_{ref}|)$ for one value. The names are
`mp_count`, `active_nodes`, `contacts`, `mass`, `volume`, `kinetic_energy`, `max_velocity`, `mean_pressure`, the bounding
box of the material points `lower_{x,y,z}` / `upper_{x,y,z}`, and `obstacle<i>_{x,y,z,vx,vy,vz,fx,fy,fz}` for obstacle `i`.

The reference values hold **only for the step count of the ctest command**. To regenerate them, remove `reference:`
and copy the block printed by the run.

## MFront tests

When exaMPM is built with MGIS and `mfront`, the build compiles `example/mfront_behaviours/*.mfront` into
`<build>/example/mfront_behaviours/src/libBehaviour.so` (target `mfront_behaviours`), and `add_mfront_test` registers
the MFront duplicates (2 threads, `LD_LIBRARY_PATH` set to the TFEL libraries): `taylor_bar_mfront`,
`sphere_impacting_structure_mfront`, `slope_two_layers_mfront` and the variants `planar_impact_mfront`,
`planar_impact_mfront_small_strain`. The CI does not build TFEL and MGIS: they are not covered there.

## Continuous integration

`.github/workflows/install.yml` (Ubuntu 24.04, mpich), on every push and pull request:

1. builds onika and exaNBody from their `main` branches (cached by commit);
2. builds and installs mpmxdem (branch `add_cmake`, without the 2D part);
3. builds exaMPM, runs `ctest` and `cmake --install`;
4. checks the installed files and runs the installed `exaMPM` on `example/empty/empty.msp`.

## Comparing with mpmxdem

The CMake target of mpmxdem gives the path of its `mpmbox3D` solver (`MPMXDEM_MPMBOX3D`). To compare a port:

- use `obstacles: { legacy_plane: true }` and `mpm_vtk_output: [ mpm_write_paraview, save_mp_pos ]`;
- run both codes for the same number of steps on one thread;
- compare `mpm_mppos/mpPos<n>.txt` with mpmxdem's `mpPos<n>.txt` (6 significant digits).
