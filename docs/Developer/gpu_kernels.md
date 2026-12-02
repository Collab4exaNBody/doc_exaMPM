---
icon: fontawesome/solid/microchip
---

# GPU Kernels

Kernels are written once, as functors, and run with OpenMP on the CPU or with CUDA on the GPU. The choice is made at
run time (`--nogpu false` enables the GPU).

## Per-material-point kernels

`compute_mps(grid, mp_cells, func, pec, field::a, field::b, ...)` (in `include/exaMPM/mpm_gpu.h`) calls
`func(a, b, ...)` for every material point of the cells listed in `mp_cells`. Arguments are references for the fields
the kernel writes. `EXAMPM_GPU_PARTICLE_FUNCTOR(F)` declares the functor GPU compatible.

## Per-node kernels

Node loops use onika's `parallel_for` over `active_nodes`, the nodes of the material point stencils listed by
`reset_nodes` (never over all the nodes: most are empty). Nodal values written outside this list are not zeroed at the
next step. `mpm_nodes(grid_cell_values)` gives raw pointers to the nodal
fields. `EXAMPM_GPU_FOR_FUNCTOR(F)` declares the functor GPU compatible:

```cpp linenums="1"
struct GridMomentumRate
{
  MPMNodes nodes;
  double dt;
  const size_t* list;  // nodes to update (nullptr: all nodes)

  ONIKA_HOST_DEVICE_FUNC void operator()(size_t n) const
  {
    const size_t c = list ? list[n] : n;
    const size_t i = c * nodes.stride;
    for (int d = 0; d < 3; d++)
    {
      nodes.qdot[i + d] = nodes.fb[i + d] + nodes.f[i + d];
      nodes.q[i + d] += nodes.qdot[i + d] * dt;
    }
  }
};
EXAMPM_GPU_FOR_FUNCTOR(GridMomentumRate)

// in execute():
const bool sparse = active_nodes.has_value();   // OPTIONAL slot
const size_t n = sparse ? active_nodes->size() : grid_cell_values->number_of_cells();
if (n == 0) return;
GridMomentumRate func{mpm_nodes(*grid_cell_values), *dt, sparse ? active_nodes->data() : nullptr};
onika::parallel::parallel_for(n, func, parallel_execution_context());
```

## Rules inside a kernel

- The functor is trivially copyable: values and raw pointers only, and a `const` call operator marked
  `ONIKA_HOST_DEVICE_FUNC`.
- No virtual calls, STL containers, allocations, exceptions or logging.
- Scatter to the nodes (P2G) with `ONIKA_CU_ATOMIC_ADD`.
- Arrays read by a kernel (e.g. the obstacles, the contact laws) are copied to `onika::memory::CudaMMVector`
  (`PRIVATE` slots of the operator).
- Small linear algebra: `Vec3d`, `Mat3d` and their functions (`dot`, `cross`, `norm`, `transpose`, ...) from
  onika, and `include/exaMPM/mat9.h` (port of toofus `mat9`, with the symmetric eigen decomposition used by
  Mohr-Coulomb and von Mises).

!!! tip "Checking that a kernel runs on the GPU"

    Run with `--nogpu false --profiling-summary true`: the GPU time of each operator is printed in parentheses.
