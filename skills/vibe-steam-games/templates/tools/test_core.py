"""Builds and runs the engine-free rules' tests (CMakeLists.txt, Tests/).   py tools/test_core.py [part of a test's name]"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game  # noqa: E402

BUILD = os.path.join(game.REPO, "build", "core")


def main():
    cmake = game.cmake()
    if not cmake:
        print("FAIL no CMake: Visual Studio Installer, \"C++ CMake tools for Windows\"")
        return 1
    for step in ([cmake, "-S", game.REPO, "-B", BUILD], [cmake, "--build", BUILD, "--config", "Release"]):
        if subprocess.run(step).returncode:
            return 1
    for exe in (os.path.join(BUILD, "Release", "core_tests.exe"), os.path.join(BUILD, "core_tests.exe"), os.path.join(BUILD, "core_tests")):
        if os.path.exists(exe):
            return subprocess.run([exe, *sys.argv[1:]]).returncode
    print("FAIL no core_tests in " + BUILD)
    return 1


if __name__ == "__main__":
    sys.exit(main())
