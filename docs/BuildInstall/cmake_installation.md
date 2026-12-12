---
icon: simple/cmake
---

# **Installation with CMake**

The required minimal `CMake` version is `3.26`. The commands below use these environment variables (choose your own
paths):

<div class="center-table" markdown>

| Variable | Meaning |
|---|---|
| `ONIKA_SRC_DIR` / `ONIKA_INSTALL_DIR` | onika source tree / install prefix |
| `XNB_SRC_DIR` / `XNB_INSTALL_DIR` | exaNBody source tree / install prefix |
| `MPMXDEM_SRC_DIR` / `MPMXDEM_INSTALL_DIR` | mpmxdem source tree (branch `add_cmake`) / install prefix |
| `EXAMPM_SRC_DIR` / `EXAMPM_INSTALL_DIR` | exaMPM source tree / install prefix |
| `TFEL_SRC_DIR` / `TFEL_INSTALL_DIR` | TFEL (MFront) source tree / install prefix (optional) |
| `MGIS_SRC_DIR` / `MGIS_INSTALL_DIR` | MGIS source tree / install prefix (optional) |

</div>

## **Requirements**

- CMake ≥ 3.26, a C++20 compiler with OpenMP, MPI and `yaml-cpp`;
- git and network access when configuring mpmxdem (it fetches [toofus](https://github.com/richefeu/toofus));
- optional: CUDA, to run the kernels on NVIDIA GPUs;
- optional: TFEL/MFront and MGIS, for the [MFront behaviours](../User/ConstitutiveModels/mfront.md).

=== "Ubuntu / Debian"

    ```bash linenums="1"
    sudo apt install cmake g++ libyaml-cpp-dev mpich libmpich-dev
    ```

=== "yaml-cpp from sources"

    See the [exaStamp documentation](https://collab4exanbody.github.io/doc_exaStamp/BuildInstall/cmake_installation.html)
    for a `yaml-cpp` build with CMake, then add `-DCMAKE_PREFIX_PATH=${YAML_CPP_INSTALL_DIR}` to the onika command.

## **Onika**

`onika` is the component-based HPC platform under exaNBody: operators, YAML, OpenMP, CUDA/HIP.

=== "`Linux x GCC`"

    ```bash linenums="1"
    git clone https://github.com/Collab4exaNBody/onika.git ${ONIKA_SRC_DIR}
    cmake -S ${ONIKA_SRC_DIR} -B build-onika -DCMAKE_BUILD_TYPE=Release \
          -DCMAKE_INSTALL_PREFIX=${ONIKA_INSTALL_DIR} \
          -DONIKA_BUILD_CUDA=OFF
    cmake --build build-onika --target install -j10
    ```

=== "`Linux x GCC x CUDA`"

    ```bash linenums="1"
    git clone https://github.com/Collab4exaNBody/onika.git ${ONIKA_SRC_DIR}
    cmake -S ${ONIKA_SRC_DIR} -B build-onika -DCMAKE_BUILD_TYPE=Release \
          -DCMAKE_INSTALL_PREFIX=${ONIKA_INSTALL_DIR} \
          -DONIKA_BUILD_CUDA=ON \
          -DCMAKE_CUDA_COMPILER=$(which nvcc) \
          -DCMAKE_CUDA_ARCHITECTURES=${ARCH}
    cmake --build build-onika --target install -j10
    ```

    `${ARCH}` is the GPU architecture, e.g. `80` for an A100, `89` for an RTX 40xx.

## **exaNBody**

```bash linenums="1"
git clone https://github.com/Collab4exaNBody/exaNBody.git ${XNB_SRC_DIR}
source ${ONIKA_INSTALL_DIR}/bin/setup-env.sh
cmake -S ${XNB_SRC_DIR} -B build-exanb -DCMAKE_BUILD_TYPE=Release \
      -Donika_DIR=${ONIKA_INSTALL_DIR} \
      -DCMAKE_INSTALL_PREFIX=${XNB_INSTALL_DIR}
cmake --build build-exanb --target install -j10
```

## **mpmxdem**

exaMPM uses an installed mpmxdem (headers of toofus, `PBC3D` library, and the reference solver `mpmbox3D`). Only the
3D part is needed, so the 2D part (which needs OpenGL/GLUT) is disabled:

```bash linenums="1"
git clone --branch add_cmake https://github.com/richefeu/mpmxdem.git ${MPMXDEM_SRC_DIR}
cmake -S ${MPMXDEM_SRC_DIR} -B build-mpmxdem -DCMAKE_BUILD_TYPE=Release \
      -DMPMXDEM_BUILD_2D=OFF \
      -DCMAKE_INSTALL_PREFIX=${MPMXDEM_INSTALL_DIR}
cmake --build build-mpmxdem --target install -j10
```

!!! tip

    Add `-DFETCHCONTENT_SOURCE_DIR_TOOFUS=<path>` to use a local copy of toofus instead of downloading it.

## **MFront and MGIS (optional)**

The `mfront` operator calls behaviours written with [MFront](https://thelfer.github.io/tfel/web/index.html) through
[MGIS](https://thelfer.github.io/mgis/web/index.html). It is built only if exaMPM finds MGIS; the MFront examples are
tested only if `mfront` is found as well. Tested with TFEL 5.1.0 and MGIS 3.1:

```bash linenums="1"
git clone --branch TFEL-5.1.0 https://github.com/thelfer/tfel.git ${TFEL_SRC_DIR}
cmake -S ${TFEL_SRC_DIR} -B build-tfel -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=${TFEL_INSTALL_DIR} \
      -Denable-fortran=OFF -Denable-python=OFF -Denable-python-bindings=OFF \
      -Denable-cast3m=OFF -Denable-aster=OFF -Denable-abaqus=OFF -Denable-ansys=OFF -Denable-europlexus=OFF \
      -Denable-calculix=OFF -Denable-comsol=OFF -Denable-diana-fea=OFF -Denable-lsdyna=OFF -Denable-cyrano=OFF \
      -Denable-zmat=OFF -Denable-reference-doc=OFF -Denable-website=OFF -Denable-doxygen-doc=OFF
cmake --build build-tfel --target install -j10

git clone --branch MFrontGenericInterfaceSupport-3.1 \
    https://github.com/thelfer/MFrontGenericInterfaceSupport.git ${MGIS_SRC_DIR}
cmake -S ${MGIS_SRC_DIR} -B build-mgis -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=${MGIS_INSTALL_DIR} \
      -Denable-parallel-stl-algorithms=OFF -Denable-python-bindings=OFF -Denable-fortran-bindings=OFF \
      -Denable-c-bindings=OFF -Denable-website=OFF -Denable-doxygen-doc=OFF
cmake --build build-mgis --target install -j10
```

Then add to the exaMPM `cmake` command below:

```bash
      -DMFrontGenericInterface_DIR=${MGIS_INSTALL_DIR}/share/mgis/cmake \
      -DMFRONT_EXECUTABLE=${TFEL_INSTALL_DIR}/bin/mfront
```

The configuration prints `MGIS : ...` and `mfront : ...` when they are found, and the build compiles the behaviours of
`example/mfront_behaviours/`. The behaviour libraries need the TFEL libraries at run time (the tests set it):

```bash
export LD_LIBRARY_PATH=${TFEL_INSTALL_DIR}/lib:${LD_LIBRARY_PATH}
export PATH=${TFEL_INSTALL_DIR}/bin:${PATH}    # to run mfront by hand (it calls tfel-config)
```

!!! note

    `-Denable-parallel-stl-algorithms=OFF` avoids MGIS's dependency on TBB (needed by libstdc++'s parallel algorithms).

## **exaMPM installation**

```bash linenums="1"
git clone https://github.com/Collab4exaNBody/exaMPM.git ${EXAMPM_SRC_DIR}
source ${XNB_INSTALL_DIR}/bin/setup-env.sh   # also sources onika's environment
cmake -S ${EXAMPM_SRC_DIR} -B build-exampm -DCMAKE_BUILD_TYPE=Release \
      -Donika_DIR=${ONIKA_INSTALL_DIR} \
      -DexaNBody_DIR=${XNB_INSTALL_DIR} \
      -Dmpmxdem_DIR=${MPMXDEM_INSTALL_DIR} \
      -DCMAKE_INSTALL_PREFIX=${EXAMPM_INSTALL_DIR}    # MFront: add the two options above
cmake --build build-exampm -j10
ctest --test-dir build-exampm --output-on-failure
cmake --install build-exampm
```

`ctest` runs short versions of all the example decks (see [Tests](../Developer/tests.md)).

!!! note "GPU support"

    exaMPM has no GPU option of its own: it is GPU-enabled when onika is built with `ONIKA_BUILD_CUDA=ON`. Sourcing
    exaNBody's `setup-env.sh` before configuring sets the right compilers.

## **Installed layout**

```text
${EXAMPM_INSTALL_DIR}/
├── bin/
│   ├── exaMPM          # execution wrapper (sources setup-env.sh, then runs onika-exec)
│   └── setup-env.sh    # LD_LIBRARY_PATH, ONIKA_CONFIG_PATH, ONIKA_PLUGIN_PATH, ONIKA_DATA_PATH
├── lib/                # exaMPM plugins and exaNBody plugins rebuilt for the exaMPM grid
└── data/config/
    ├── main-config.msp     # default simulation graph, loaded by every run
    └── config_globals.msp  # default global values
```
