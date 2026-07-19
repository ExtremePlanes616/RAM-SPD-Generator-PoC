# RAM-SPD-Generator-PoC
A Proof of Concept for a RAM SPD Generator, which in effect, will create a hex file for SPD writing, more details in the README

FAQ
Q: What does this project do?
A: This project generates a 256-byte SPD data blob and allows you to save it as a binary file. SPD data is used by system firmware to identify DRAM modules, and this tool is meant for experimentation, repair workflows, and educational use.

Q: How does the SPD generator work?
A: The generator creates SPD data from selected module characteristics such as CPU memory controller family, CPU microarchitecture, module type, rank, capacity, speed, and PCB side. It produces a placeholder SPD image suitable for testing and learning rather than a fully validated production SPD.

Q: How does the PCB generator fit in?
A: The PCB generator produces a simple SVG preview of a RAM module and a basic Gerber-style file. It is meant to help users visualize the module layout, not to generate final manufacturing-ready boards.

Q: Why is this licensed under AGPL-3.0?
A: AGPL-3.0 is a strong copyleft license that requires anyone who distributes or offers this software over a network to also provide the source code under the same terms. That means a company cannot take the code, build a proprietary service or product, and hide the source changes from users.

Q: Can it stop illegal copies by companies?
A: It helps by making the project legally protective. If a company uses or modifies this software in a service or product, AGPL-3.0 requires them to release the modified source code. That creates a legal barrier against undisclosed proprietary forks or hidden commercial versions.

Q: What is the CPU setting for?
A: Modern RAM controllers are integrated into CPUs, so this setting expresses the target CPU memory controller family. The tool also lets you select a CPU microarchitecture, which is useful for modeling differences in how different CPU generations handle memory.

Q: Can I use this to create ECC memory for non-ECC modules?
A: No. Do not attempt to convert non-ECC memory into ECC memory with this tool. ECC requires a valid ECC-capable module and supporting hardware. Use the ECC templates only when you already have an ECC-capable module.

Q: Can I use this to make a GDDR5 or GDDR6X module?
A: No. This project is designed around standard DDR3/DDR4/DDR5 SPD conventions for system memory modules, not graphics memory. GDDR5/GDDR6X use different signaling, timing, and configuration tables, and they do not follow standard JEDEC SPD layouts used by regular desktop/server RAM. Trying to model GDDR memory here would be inaccurate and is outside the scope of this tool.

Usage:
- Run `python ram_spd_generator.py`
- Choose a template or set CPU, rank, capacity, speed, module type, and CPU microarchitecture
- Click `Generate SPD Bytes` and then `Save SPD File` to write a 256-byte binary SPD file

Please do not attempt to make NonECC memory become ECC with this; you need a valid ECC memory module to begin or use the ECC templates included in the preset list.

Important: If you are using a modern Python environment, PEP 668 can prevent the project from running when your interpreter is managed by a system package manager or an isolated environment without an active virtual environment. This project is intended to be run from a normal Python installation or a dedicated virtual environment, not directly from a system-managed runtime. If you are on Linux, create a venv with `python -m venv .venv` and activate it first.

If you choose a VM, use an older Linux distribution build or a Windows VM, because PEP 668 can also interfere with newer distro-managed interpreters in a VM environment. Avoid running this directly from a modern distro’s system Python if that interpreter is subject to PEP 668 restrictions.
