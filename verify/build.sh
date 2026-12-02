#!/bin/sh
# Builds the C++ tools that the scripts in verify/ call.
# Binaries are written next to the sources and are listed in .gitignore.
# Usage: sh verify/build.sh        (set CXX to use another compiler)
set -e
cd "$(dirname "$0")"
CXX=${CXX:-clang++}
FLAGS="-O3 -std=c++17"
$CXX $FLAGS fixpoint.cpp -o fixpoint
$CXX $FLAGS price.cpp -o price
$CXX $FLAGS nonvacuity.cpp -o nonvacuity
$CXX $FLAGS price_queries.cpp -o price-queries
$CXX $FLAGS compare_sm2.cpp -o compare-sm2
$CXX $FLAGS ../audit-checks/sm.cpp -o original-sm
echo "built: fixpoint price nonvacuity price-queries compare-sm2 original-sm"
