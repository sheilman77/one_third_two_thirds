Code for verifying the 1/3-2/3 conjecture, accompanying the Hexagon Math manuscript https://hexagonmath.org/2612.02085

Finite checks for the balance conjecture and its stability extension

Run these commands from the directory containing anc/. The default run
restores the verification tree in a temporary directory, runs bash verify.sh
and removes that directory when the process exits.

  python3 anc/replay.py
  python3 anc/replay.py --with-gap
  python3 anc/replay.py --gap-only
  python3 anc/replay.py --quick

The second command runs both the main proof and the extra one-child checks.
The third runs just the extra checks. The last generates four sets of
scores without compiling or verifying the polynomial inequalities.

To inspect the files before running the checks, use a new directory.

  python3 anc/replay.py --extract work
  cd work
  JOBS=4 bash verify.sh
  JOBS=4 python3 -B gap/replay.py
  python3 -B alternative.py

The last command is a supplementary enumeration of the main proof's final
tree. To keep the working directory after a run, use --keep DIR in place
of --extract DIR. The directory must be new in either case.

Use 64-bit Linux with writable, executable temporary storage, Bash, standard
Unix tools, Python 3.10 or later with assertions enabled, GNU g++ supporting
C++17, signed 128-bit arithmetic and signed-overflow sanitization, and the
GMP C/C++ development libraries. Python uses only its standard library.
The checks run offline. JOBS defaults to 4 and accepts 1 through 64.

The launcher checks the SHA-256 hashes before restoration. For an independent
integrity check, run (cd anc && sha256sum -c SHA256SUMS.txt). The first
column of paths.txt gives the working path and the second gives the stored
path. Files with suffixes other than .py or .txt are plain text listings
with .txt appended, such as seven/pivot.cpp.txt. A dash represents an
empty file. Restoration preserves the original bytes and filenames.
The text of ranks/width-32-gap.tex and the two C# listings are inputs to
the comparisons of constants. The rank recurrence runs in C++.

Guide to the working tree

  ranks/ and minima/       Input rank estimates and first-label reduction
  opening/                 Sections 2 and 10, early predecessor sets
  universal/               Section 3, displacement with two ideals
  third/ and bzero/        Sections 4 and 5, third child and missing codes
  bounds.py, tightbounds.py, early/ and insert/
                           Sections 6 to 9, insertion and delayed points
  five/ and twelve/        Sections 11 and 12, exceptional words
  insert/ and seven/       Section 13, terminal prefix checks
  gap/ and gap/special/    Stability extension, one-child case
  seven/pivot.cpp          Shared polynomial checker for both proofs

The included logs record earlier runs. They are not proof inputs.
  verification.log
  alternative.log
  gap/verification.log
