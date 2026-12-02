---
icon: material/book-open-variant
---

# References

## Citing exaMPM

There is no reference paper for `exaMPM` yet. Please cite the software, together with exaNBody and mpmxdem:

```{ .bibtex .copy }
@software{exampm,
  title   = {exaMPM: a Material Point Method application on top of onika and exaNBody},
  year    = {2026},
  version = {0.1.0},
  url     = {https://github.com/Collab4exaNBody/exaMPM},
  license = {GPL-3.0}
}
```

## exaNBody

Thierry Carrard, Raphaël Prat, Guillaume Latu, Killian Babilotte, Paul Lafourcade, Lhassan Amarsid, and Laurent
Soulard. *ExaNBody: a HPC framework for N-body applications.* In Euro-Par 2023: Parallel Processing Workshops,
342–354. Springer Nature Switzerland, 2024.
[doi:10.1007/978-3-031-50684-0_27](https://link.springer.com/chapter/10.1007/978-3-031-50684-0_27)

## mpmxdem

The physics of exaMPM (shape functions, modified Lagrangian scheme, Mohr-Coulomb model, obstacles and contact law)
is ported from [mpmxdem](https://github.com/richefeu/mpmxdem), an MPM code that can also embed periodic DEM
simulations at the material points to build a numerically homogenized constitutive law.

## Finite strain plasticity

The finite strain models and the Taylor bar analysis follow:

- J. C. Simo. *Algorithms for static and dynamic multiplicative plasticity that preserve the classical return mapping
  schemes of the infinitesimal theory.* Computer Methods in Applied Mechanics and Engineering 99, 61–112, 1992.
- G. R. Johnson, W. H. Cook. *A constitutive model and data for metals subjected to large strains, high strain rates and
  high temperatures.* Proceedings of the 7th International Symposium on Ballistics, 541–547, 1983.
- E. A. de Souza Neto, D. Perić, D. R. J. Owen. *Computational Methods for Plasticity: Theory and Applications.* Wiley,
  2008.
- G. I. Taylor. *The use of flat-ended projectiles for determining dynamic yield stress. I. Theoretical
  considerations.* Proceedings of the Royal Society of London A 194, 289–299, 1948.

## Related codes

- [exaStamp](https://github.com/Collab4exaNBody/exaStamp) — molecular dynamics on exaNBody
  ([documentation](https://collab4exanbody.github.io/doc_exaStamp/))
- [exaDEM](https://github.com/Collab4exaNBody/exaDEM) — discrete element method on exaNBody
- [onika](https://github.com/Collab4exaNBody/onika), [exaNBody](https://github.com/Collab4exaNBody/exaNBody) —
  the underlying frameworks
