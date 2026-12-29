#!/usr/bin/env bash
# Build the per-member test package tree the brief requires, and move the existing
# tests into it.
#
# The brief fixes the layout:
#     <student_user_id>/test/blackbox/<which_technique>/
#     <student_user_id>/test/whitebox/<which_technique>/
# so the directory is named after the university IT username (the ab123 form), NOT
# the 9-digit student number - a Python package name cannot start with a digit.
#
# Usage:
#   bash scripts/rename_test_packages.sh <m1_username> <m2_username> <m3_username> <m4_username>
#
# The technique directory names MUST match what Lectures 8-10 actually taught.
# Override the defaults below by exporting BLACKBOX_TECHNIQUES and
# WHITEBOX_TECHNIQUES as space-separated lists before running, for example:
#   BLACKBOX_TECHNIQUES="category_partition boundary_value random_testing" \
#   bash scripts/rename_test_packages.sh gk259 ka259 sv269 hs269
set -euo pipefail

if [ "$#" -ne 4 ]; then
  echo "Usage: bash scripts/rename_test_packages.sh <m1> <m2> <m3> <m4>" >&2
  echo "  usernames in slice order: scanner, complexity, rules, scoring" >&2
  exit 1
fi

U_M1="$1"; U_M2="$2"; U_M3="$3"; U_M4="$4"

# A username becomes a Python package name, so validate it before creating
# anything. An empty argument would otherwise create directories at the
# filesystem root, and a 9-digit student number would create a package that
# cannot be imported at all - the failure would only surface much later as a
# collection error on a lab machine.
for user in "$U_M1" "$U_M2" "$U_M3" "$U_M4"; do
  if [ -z "$user" ]; then
    echo "A username is empty. Pass all four university usernames." >&2
    exit 1
  fi
  case "$user" in
    [0-9]*)
      echo "'$user' starts with a digit, so it cannot be a Python package name." >&2
      echo "Use the university IT username (the ab123 form), not the student number." >&2
      exit 1 ;;
    *[!A-Za-z0-9_]*)
      echo "'$user' contains a character that is not valid in a package name." >&2
      exit 1 ;;
  esac
done

# Defaults - CONFIRM THESE AGAINST LECTURES 8-10 BEFORE COMMITTING.
BLACKBOX_TECHNIQUES="${BLACKBOX_TECHNIQUES:-equivalence_partitioning boundary_value_analysis category_partition random_testing}"
WHITEBOX_TECHNIQUES="${WHITEBOX_TECHNIQUES:-statement_coverage branch_coverage path_coverage symbolic_execution concolic_testing}"

# Create a package marker only if it is not already there, so that re-running
# this script never truncates a file someone has edited.
touch_package() {
  if [ ! -f "$1" ]; then
    : > "$1"
  fi
}

# Which existing test file seeds which member's packages.
seed_for() {
  case "$1" in
    "$U_M1") echo "tests/test_m1_scanner.py" ;;
    "$U_M2") echo "tests/test_m2_complexity.py" ;;
    "$U_M3") echo "tests/test_m3_rules.py" ;;
    "$U_M4") echo "tests/test_m4_scoring.py" ;;
  esac
}

slice_for() {
  case "$1" in
    "$U_M1") echo "scanning and line metrics (US01-US09)" ;;
    "$U_M2") echo "complexity metrics (US10-US18)" ;;
    "$U_M3") echo "rule engine and severity (US19-US27)" ;;
    "$U_M4") echo "scoring, history and persistence (US28-US36)" ;;
  esac
}

for user in "$U_M1" "$U_M2" "$U_M3" "$U_M4"; do
  echo "== $user : $(slice_for "$user")"
  mkdir -p "$user/test"
  touch_package "$user/__init__.py"
  touch_package "$user/test/__init__.py"

  for kind in blackbox whitebox; do
    mkdir -p "$user/test/$kind"
    touch_package "$user/test/$kind/__init__.py"

    if [ "$kind" = "blackbox" ]; then
      techniques="$BLACKBOX_TECHNIQUES"
    else
      techniques="$WHITEBOX_TECHNIQUES"
    fi

    for technique in $techniques; do
      dir="$user/test/$kind/$technique"
      mkdir -p "$dir"
      touch_package "$dir/__init__.py"
      if [ ! -f "$dir/README.md" ]; then
        printf '%s\n' \
          "# $user - $kind - $technique" \
          "" \
          "Test cases for $(slice_for "$user") using the $technique technique only." \
          "" \
          "Every test file in here must open with a comment naming the technique and the" \
          "function under test, and every function in this member's slice must have at" \
          "least one test case here." \
          "" \
          "Run just these:" \
          "" \
          "    python -m pytest $dir -v" \
          > "$dir/README.md"
      fi
      echo "   $dir"
    done
  done

  # Seed the first black-box technique directory with the member's existing tests.
  seed="$(seed_for "$user")"
  first_bb="$(echo "$BLACKBOX_TECHNIQUES" | awk '{print $1}')"
  target="$user/test/blackbox/$first_bb/$(basename "$seed")"
  if [ -f "$seed" ] && [ ! -f "$target" ]; then
    git mv "$seed" "$target" 2>/dev/null || mv "$seed" "$target"
    echo "   seeded $target from $seed"
  fi
done

# The shared model and CLI tests are group plumbing, not a member's graded slice.
mkdir -p tests
echo
echo "Left in tests/ (group plumbing, not a graded slice): $(ls tests/ 2>/dev/null | tr '\n' ' ')"

# Point pytest at every root. The previous file is kept, because it may hold
# options added since this script was written.
if [ -f pytest.ini ]; then
  cp pytest.ini pytest.ini.bak
  echo "Previous pytest.ini saved as pytest.ini.bak - re-apply any custom options."
fi
cat > pytest.ini <<EOF
[pytest]
testpaths = tests $U_M1 $U_M2 $U_M3 $U_M4
python_files = test_*.py
python_functions = test_*
addopts = -ra
EOF

echo
echo "Updated pytest.ini. Now run:"
echo "  python -m pytest -v"
echo "  python -m coverage run -m pytest && python -m coverage report -m"
echo
echo "Then split each seeded file so that each technique directory holds the tests that"
echo "actually use that technique - a single file dumped in one directory does not meet"
echo "the rubric, which checks that each technique has its own package and its own cases."
