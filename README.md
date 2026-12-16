About openroad-feedstock
========================

Feedstock license: [BSD-3-Clause](https://github.com/jimfangx/openroad-feedstock/blob/main/LICENSE.txt)

Home: https://theopenroadproject.org/

Package license: BSD-3-Clause

Summary: OpenROAD RTL-to-GDS physical design tool (command-line build)

Development: https://github.com/The-OpenROAD-Project/OpenROAD

Documentation: https://openroad.readthedocs.io/

OpenROAD is an integrated chip physical design tool covering floorplanning,
placement, clock tree synthesis, routing, parasitic extraction and static
timing analysis (OpenSTA). This package is built from an OpenROAD release
tag without the GUI and Python interface, and bundles the OR-Tools
runtime library it links against.

Current build status
====================


<table><tr>
    <td>GitHub Actions</td>
    <td>
      <a href="https://github.com/jimfangx/openroad-feedstock/actions/workflows/conda-build.yml">
        <img src="https://github.com/jimfangx/openroad-feedstock/actions/workflows/conda-build.yml/badge.svg?event=push&branch=main">
      </a>
    </td>
  </tr>
</table>

Current release info
====================

| Name | Downloads | Version | Platforms |
| --- | --- | --- | --- |
| [![Conda Recipe](https://img.shields.io/badge/recipe-openroad-green.svg)](https://anaconda.org/jimfangx/openroad) | [![Conda Downloads](https://img.shields.io/conda/dn/jimfangx/openroad.svg)](https://anaconda.org/jimfangx/openroad) | [![Conda Version](https://img.shields.io/conda/vn/jimfangx/openroad.svg)](https://anaconda.org/jimfangx/openroad) | [![Conda Platforms](https://img.shields.io/conda/pn/jimfangx/openroad.svg)](https://anaconda.org/jimfangx/openroad) |

Installing openroad
===================

Installing `openroad` from the `jimfangx` channel can be achieved by adding `jimfangx` to your channels with:

```
conda config --add channels jimfangx
conda config --set channel_priority strict
```

How to use
----------

<details>
<summary>With conda</summary>

```
conda install openroad
```

</details>

<details>
<summary>With mamba</summary>

```
mamba install openroad
```

</details>

<details>
<summary>With pixi</summary>

```
# for adding to your local project
pixi add openroad
# for installing globally
pixi global install openroad
```

</details>

Search package versions
-----------------------

It is possible to list all of the versions of `openroad` available on your platform:

<details>
<summary>With conda</summary>

```
conda search openroad --channel jimfangx
```

</details>

<details>
<summary>With mamba</summary>

```
mamba search openroad --channel jimfangx
```

</details>

<details>
<summary>With pixi</summary>

```
pixi search openroad --channel jimfangx
```

</details>

<details>
<summary>With mamba repoquery, which may provide more information</summary>

```
# Search all versions available on your platform:
mamba repoquery search openroad --channel jimfangx

# List packages depending on `openroad`:
mamba repoquery whoneeds openroad --channel jimfangx

# List dependencies of `openroad`:
mamba repoquery depends openroad --channel jimfangx
```

</details>




Updating openroad-feedstock
===========================

If you would like to improve the openroad recipe or build a new
package version, please fork this repository and submit a PR. Upon submission,
your changes will be run on the appropriate platforms to give the reviewer an
opportunity to confirm that the changes result in a successful build. Once
merged, the recipe will be re-built and uploaded automatically to the
`jimfangx` channel, whereupon the built conda packages will be available for
everybody to install and use from the `jimfangx` channel.
Note that all branches in the jimfangx/openroad-feedstock are
immediately built and any created packages are uploaded, so PRs should be based
on branches in forks, and branches in the main repository should only be used to
build distinct package versions.

In order to produce a uniquely identifiable distribution:
 * If the version of a package **is not** being increased, please add or increase
   the [``build/number``](https://docs.conda.io/projects/conda-build/en/latest/resources/define-metadata.html#build-number-and-string).
 * If the version of a package **is** being increased, please remember to return
   the [``build/number``](https://docs.conda.io/projects/conda-build/en/latest/resources/define-metadata.html#build-number-and-string)
   back to 0.

Feedstock Maintainers
=====================

* [@jimfangx](https://github.com/jimfangx/)

