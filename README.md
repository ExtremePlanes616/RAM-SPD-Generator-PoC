# RAM-SPD-Generator-PoC
A Proof of Concept for a RAM SPD Generator, which in effect, will create a hex file for SPD writing, more details in the README

FAQ
Q: What is this for?
A: This is meant to make your own SPD data (256 Bytes) for modified memory modules (Useful for repair shops or at home ram repairs)
Q: Why was this made?
A: Since making the sillicon yourself is dangerous and very deadly *HF exposure, no no!* and it's also hard to make it yourself, I decided this project needed to be launched to prevent disasters
Q: Why is this using AGPL3?
A: To prevent a "Baidu Studio" esque problem from happening to my code and to prevent people from making undocumented edits to the source code like Baidu did
Q: What is CPU for
A: As the northbridge and southbridge went to sleep with the fishes since Gansta Intel knew they where a problem, aka they where both removed and intergrated on the CPUs instead post SandyBridge I think? anyways that's for the CPU Memory Controller itself!
Q: can this be used to make ECC modules?
A: I would avoid ECC modules making on your own without a valid ECC one to deal with
Q: Why a gui?
A: Because a gui is a good thing for this
Q: This is good, and will memory companies take it?
A: Yeah, they will have a good chance of taking this project and asborbing it, but the AGPL3 can stop illegal attempts at that

Usage:
- Run `python ram_spd_generator.py`
- Choose a template or set CPU, rank, capacity, speed, module type, and CPU microarchitecture
- Click `Generate SPD Bytes` and then `Save SPD File` to write a 256-byte binary SPD file

Please do not attempt to make NonECC memory become ECC with this; you need a valid ECC memory module to begin or use the ECC templates included in the preset list.

Important: If you are using a modern Python environment, PEP 668 can prevent the project from running when your interpreter is managed by a system package manager or an isolated environment without an active virtual environment. This project is intended to be run from a normal Python installation or a dedicated virtual environment, not directly from a system-managed runtime. If you are on Linux, create a venv with `python -m venv .venv` and activate it first.

If you choose a VM, use an older Linux distribution build or a Windows VM, because PEP 668 can also interfere with newer distro-managed interpreters in a VM environment. Avoid running this directly from a modern distro’s system Python if that interpreter is subject to PEP 668 restrictions.
