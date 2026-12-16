# Maintaining openroad-feedstock

Builds [OpenROAD](https://github.com/The-OpenROAD-Project/OpenROAD) from its quarterly
release tags (`26Q1`, `26Q2`, ...) and publishes it to the `ucb-bar` Anaconda channel.
conda-forge has no OpenROAD package, and the `litex-hub` builds stopped in early 2024.

```sh
conda create -n openroad -c ucb-bar -c conda-forge openroad=26Q1
```

The package is a command-line build (no GUI, no Python module) for x86_64 Linux with
glibc 2.34 or newer (RHEL/Rocky/Alma 9, Ubuntu 22.04+). It is built with CMake against
conda-forge libraries, plus:

- **OR-Tools**: conda-forge only has 9.6, so the recipe uses Google's C++ binary release
  for AlmaLinux 9 at the version the OpenROAD release asks for. Only `libortools.so.9`
  (which depends on nothing but the C/C++ runtime) is shipped in the package.
- **CUDD**: not on conda-forge; built from OpenROAD's fork as a static library and
  linked in.

## Hammer / Chipyard compatibility

Hammer's OpenROAD plugin uses OpenSTA's *corners* API (`define_corners`,
`read_liberty -corner`). OpenSTA replaced corners with *scenes*: from `26Q2`,
`define_corners` is a deprecated wrapper, and current development builds drop it and
`read_liberty -corner` entirely. Chipyard pins `openroad=26Q1`, the release its Sky130
flow is tested with; `26Q2` and later are untested with Hammer. The nightly job keeps
publishing newer releases and older versions stay on the channel, so move the Chipyard
pin only after testing (or porting) Hammer's plugin.

## One-time setup

1. **Anaconda upload token.** Create an API token for the `ucb-bar` organization on
   anaconda.org (Settings → Access, or
   `anaconda auth --create --org ucb-bar --name feedstock-upload --scopes "api:write api:read"`).
2. **GitHub secret.** Store it as an Actions secret named `BINSTAR_TOKEN`, either on
   this repository (Settings → Secrets and variables → Actions) or once as a
   `ucb-bar` organization secret shared with the feedstock repositories. The build
   workflow (`.github/workflows/conda-build.yml`) reads only this secret.

No other credentials are needed: the nightly job uses the workflow's built-in
`GITHUB_TOKEN`, with the `contents: write` and `actions: write` permissions it
declares. If the organization restricts workflow permissions, allow these under
Settings → Actions → General.

## How updates happen

- `.github/workflows/check-upstream.yml` runs daily (and on demand from the Actions
  tab). It runs `.github/check_upstream.py`, which finds the newest `YYQn` tag
  upstream. If it is newer than `recipe/recipe.yaml`, the script also reads that tag's
  `etc/DependencyInstaller.sh` for the OR-Tools and CUDD versions (updating the
  OR-Tools `sha256` when it changes), resets the build number, commits to `main`, and
  starts `conda-build.yml` with `workflow_dispatch` (a push made with `GITHUB_TOKEN`
  does not trigger workflows on its own).
- `conda-build.yml` builds and tests the package, and uploads it to `ucb-bar/main`
  for builds of `main` only (pull requests build without uploading).
- New releases can change dependencies beyond OR-Tools/CUDD (or drop the CMake build,
  as OpenROAD's development branch has for Bazel). Such a bump fails to build and
  nothing is uploaded; fix the recipe on a branch, check it with a pull request, then
  merge to publish.
- GitHub disables scheduled workflows in repositories with no activity for 60 days;
  re-enable it from the Actions tab if that happens.

## Editing the recipe

Edit only `recipe/` and `conda-forge.yml`, then regenerate the CI files:

```sh
conda smithy rerender -c auto
```

`.github/check_upstream.py`, `.github/workflows/check-upstream.yml` and this file
are not generated and are left alone by rerendering.

## Building locally

```sh
rattler-build build --recipe ./recipe -m ./.ci_support/linux_64_.yaml
# or, in the same container as CI:
python build-locally.py linux_64_
```
