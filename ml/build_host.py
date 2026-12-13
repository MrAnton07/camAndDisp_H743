"""Compile the same detector variants for desktop evaluation from the project root."""

import argparse
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", action="store_true")
    parser.add_argument(
        "--bundled", action="store_true", help="Use checked-in student parameters"
    )
    args = parser.parse_args()
    variants = {
        "base": ["-Irun/base", "-DUSE_STUDENT=0"],
        "detector": ["-Irun", "-DUSE_STUDENT=0"],
        "fp32": ["-DSTUDENT_FP32=1"],
        "separate": ["-DSTUDENT_DSP=0", "-DSTUDENT_REUSE=0"],
        "int8": ["-DSTUDENT_DSP=0"],
        "dsp": [],
    }
    if args.control:
        variants = {"control": ["-Irun/control"]}
    for name, flags in variants.items():
        if name in ("detector", "base"):
            required = Path(flags[0][2:]) / "face_model.inc"
        elif args.control:
            required = Path("run/control/student_int8.inc")
        else:
            folder = "Core/Inc" if args.bundled else "run"
            required = Path(folder) / (
                "student_fp32.inc" if name == "fp32" else "student_int8.inc"
            )
            flags.append("-I" + folder)
        if not required.is_file():
            raise FileNotFoundError(required)
        subprocess.run(
            [
                "gcc",
                "-O3",
                "-shared",
                *flags,
                "-ICore/Inc",
                "Core/Src/face_detector.c",
                "-o",
                f"run/{name}.dll",
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
