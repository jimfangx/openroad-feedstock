#!/usr/bin/env bash
set -euxo pipefail

# CUDD: static library, needed only at build time (linked into OpenSTA).
pushd "$SRC_DIR/cudd"
autoreconf -fi
./configure --prefix="$SRC_DIR/cudd-install" --disable-shared --enable-static \
    CFLAGS="$CFLAGS -fPIC" CXXFLAGS="$CXXFLAGS -fPIC"
make -j"${CPU_COUNT}"
make install
popd

# LEMON (OpenROAD's fork): build-time only; solver backends are not used.
cmake -S "$SRC_DIR/lemon" -B lemon-build -G Ninja ${CMAKE_ARGS} \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$SRC_DIR/lemon-install" \
    -DLEMON_ENABLE_GLPK=NO -DLEMON_ENABLE_ILOG=NO -DLEMON_ENABLE_COIN=NO -DLEMON_ENABLE_SOPLEX=NO
cmake --build lemon-build -j"${CPU_COUNT}"
cmake --install lemon-build

# OR-Tools: Google's C++ binary release, unpacked outside $PREFIX so its bundled
# headers and static dependencies (abseil, protobuf, ...) stay out of the package.
ORTOOLS_ROOT="$SRC_DIR/ortools"

cmake -S "$SRC_DIR" -B build -G Ninja ${CMAKE_ARGS} \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$PREFIX" \
    -DCMAKE_PREFIX_PATH="$PREFIX;$ORTOOLS_ROOT" \
    -Dortools_ROOT="$ORTOOLS_ROOT" \
    -DUSE_SYSTEM_BOOST=ON \
    -DENABLE_TESTS=OFF \
    -DBUILD_GUI=OFF \
    -DBUILD_PYTHON=OFF \
    -DBUILD_TCLX=OFF \
    `# conda's CMAKE_ARGS restrict find_* to the host/build prefixes, so point CMake` \
    `# at CUDD/LEMON (in the work dir) and FlexLexer.h (in the build env) directly` \
    -DCUDD_LIB="$SRC_DIR/cudd-install/lib/libcudd.a" \
    -DCUDD_HEADER="$SRC_DIR/cudd-install/include/cudd.h" \
    -DLEMON_DIR="$SRC_DIR/lemon-install/share/lemon/cmake" \
    -DFLEX_INCLUDE_DIR="$BUILD_PREFIX/include"
cmake --build build -j"${CPU_COUNT}"
cmake --install build

# OpenROAD links libortools.so.9, which only depends on the C/C++ runtime.
cp -P "$ORTOOLS_ROOT"/lib64/libortools.so.9* "$PREFIX/lib/"
