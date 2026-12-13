"""Recompile only face_detector.c, reusing objects from a clean CubeIDE Release build."""

import argparse
import subprocess
from pathlib import Path

from measure import find_tool


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ide", type=Path, required=True)
    plugins = p.parse_args().ide / "plugins"

    def arm(tool, *args):
        subprocess.run([find_tool(plugins, "arm-none-eabi-" + tool), *args], check=True)

    cpu = ["-mcpu=cortex-m7", "-mfpu=fpv5-d16", "-mfloat-abi=hard", "-mthumb"]
    inc = [
        "-I" + x
        for x in [
            "Core/Inc",
            "Drivers/STM32H7xx_HAL_Driver/Inc",
            "Drivers/STM32H7xx_HAL_Driver/Inc/Legacy",
            "Drivers/CMSIS/Device/ST/STM32H7xx/Include",
            "Drivers/CMSIS/Include",
        ]
    ]
    objects = [
        Path("Release") / s.strip('"')
        for s in Path("Release/objects.list").read_text().splitlines()
        if s.strip()
    ]
    idx = objects.index(Path("Release/Core/Src/face_detector.o"))
    Path("run").mkdir(exist_ok=True)
    for name, flag in [
        ("fp32", "-DSTUDENT_FP32=1"),
        ("separate", "-DSTUDENT_REUSE=0"),
        ("int8", "-DSTUDENT_REUSE=1"),
        ("yunet", "-DUSE_STUDENT=0"),
        ("dsp", "-DSTUDENT_DSP=1"),
    ]:
        base = "run/" + name
        objects[idx] = Path(base + ".o")
        arm(
            "gcc",
            "Core/Src/face_detector.c",
            *cpu,
            "-std=gnu11",
            "-DUSE_PWR_LDO_SUPPLY",
            "-DUSE_HAL_DRIVER",
            "-DSTM32H743xx",
            flag,
            *(["-DSTUDENT_DSP=0"] if name != "dsp" else []),
            "-c",
            *inc,
            "-Os",
            "-ffunction-sections",
            "-fdata-sections",
            "-Wall",
            "--specs=nano.specs",
            "-o",
            objects[idx],
        )
        arm(
            "gcc",
            "-o",
            base + ".elf",
            *objects,
            *cpu,
            "-TSTM32H743VITX_FLASH.ld",
            "--specs=nosys.specs",
            "-Wl,--gc-sections",
            "-static",
            "--specs=nano.specs",
            "-Wl,--start-group",
            "-lc",
            "-lm",
            "-Wl,--end-group",
        )
        arm("objcopy", "-O", "binary", base + ".elf", base + ".bin")
        arm("size", "-A", base + ".elf")
        print(name, Path(base + ".bin").stat().st_size, flush=True)


if __name__ == "__main__":
    main()
