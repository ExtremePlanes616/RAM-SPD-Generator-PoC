import os
import struct
import tkinter as tk
from dataclasses import dataclass
from tkinter import filedialog, messagebox, ttk


@dataclass
class SpdTemplate:
    name: str
    cpu: str
    h_rank: str
    r_rank: str
    speed_mts: int
    capacity_gb: int
    side: str
    module_type: str


DEFAULT_TEMPLATES = [
    SpdTemplate(
        name="16GB Dual Height Rank Double Sided DDR4-2666",
        cpu="Intel",
        h_rank="Dual Height",
        r_rank="Dual Rank",
        speed_mts=2666,
        capacity_gb=16,
        side="Double Sided",
        module_type="DDR4",
    ),
    SpdTemplate(
        name="8GB Single Height Rank Single Sided DDR4-2400",
        cpu="AMD",
        h_rank="Single Height",
        r_rank="Single Rank",
        speed_mts=2400,
        capacity_gb=8,
        side="Single Sided",
        module_type="DDR4",
    ),
    SpdTemplate(
        name="32GB Dual Height Rank Double Sided DDR4-3200",
        cpu="Generic",
        h_rank="Dual Height",
        r_rank="Dual Rank",
        speed_mts=3200,
        capacity_gb=32,
        side="Double Sided",
        module_type="DDR4",
    ),
]

CPU_OPTIONS = ["Intel", "AMD", "Generic", "Mobile"]
H_RANK_OPTIONS = ["Single Height", "Dual Height", "Tall Height"]
R_RANK_OPTIONS = ["Single Rank", "Dual Rank", "Quad Rank"]
MODULE_SIDE_OPTIONS = ["Single Sided", "Double Sided"]
MODULE_TYPE_OPTIONS = ["DDR4", "DDR3", "DDR5"]


def crc16_ccitt(data: bytes, poly: int = 0x1021, init_value: int = 0xFFFF) -> int:
    crc = init_value
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ poly) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def build_spd_bytes(
    module_type: str,
    cpu_type: str,
    h_rank: str,
    r_rank: str,
    capacity_gb: int,
    speed_mts: int,
    side: str,
) -> bytes:
    spd = bytearray(256)

    # Basic SPD header for DDR4 / DDR3 / DDR5 placeholder values
    if module_type == "DDR4":
        spd[0] = 0x11  # SPD revision 1.1
        spd[2] = 0x0C  # Memory type DDR4
    elif module_type == "DDR5":
        spd[0] = 0x12  # SPD revision 1.2
        spd[2] = 0x0F  # Memory type DDR5
    else:
        spd[0] = 0x10  # SPD revision 1.0
        spd[2] = 0x08  # Memory type DDR3

    # CPU memory controller hint in the human-readable field range
    cpu_map = {"Intel": 0x01, "AMD": 0x02, "Generic": 0x03, "Mobile": 0x04}
    spd[3] = cpu_map.get(cpu_type, 0x03)

    # Module side and rank encoding in simplified SPD-like fields
    spd[4] = 0x02 if side == "Double Sided" else 0x01
    rank_map = {"Single Rank": 0x00, "Dual Rank": 0x01, "Quad Rank": 0x03}
    spd[12] = rank_map.get(r_rank, 0x00)

    height_map = {"Single Height": 0x00, "Dual Height": 0x10, "Tall Height": 0x20}
    spd[13] = height_map.get(h_rank, 0x00)

    # Capacity and speed fields using simple SPD rules
    spd[8] = min(max(capacity_gb // 2, 1), 0x1F)  # Module density approximation
    spd[9] = speed_mts // 100  # simplified speed code
    spd[10] = 0x20 if module_type == "DDR4" else 0x30 if module_type == "DDR5" else 0x10

    # Fill vendor / module labels in SPD area for user readability
    vendor_str = f"{module_type} {capacity_gb}GB {speed_mts}MT/s"
    label = f"{cpu_type} {h_rank} {r_rank} {side}"
    vendor_text = (vendor_str + " " + label).encode("ascii", errors="replace")[:32]
    spd[48:48 + len(vendor_text)] = vendor_text

    # Simple timing placeholder bytes
    tckps_ns = 1000 // (speed_mts // 2) if speed_mts else 1
    spd[20] = min(max(int(tckps_ns), 1), 255)
    spd[21] = 0x0A if module_type == "DDR4" else 0x08

    # Beyond the first 254 bytes, leave reserved values as 0
    checksum = crc16_ccitt(bytes(spd[:254]))
    spd[254] = checksum & 0xFF
    spd[255] = (checksum >> 8) & 0xFF

    return bytes(spd)


class SpdGeneratorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("RAM SPD Generator")
        self.root.geometry("620x520")
        self.root.resizable(False, False)

        self.template_var = tk.StringVar(value=DEFAULT_TEMPLATES[0].name)
        self.cpu_var = tk.StringVar(value=CPU_OPTIONS[0])
        self.h_rank_var = tk.StringVar(value=H_RANK_OPTIONS[0])
        self.r_rank_var = tk.StringVar(value=R_RANK_OPTIONS[0])
        self.speed_var = tk.IntVar(value=2666)
        self.capacity_var = tk.IntVar(value=16)
        self.side_var = tk.StringVar(value=MODULE_SIDE_OPTIONS[1])
        self.module_type_var = tk.StringVar(value=MODULE_TYPE_OPTIONS[0])
        self.status_var = tk.StringVar(value="Ready")

        self._build_ui()
        self._load_template(DEFAULT_TEMPLATES[0])

    def _build_ui(self) -> None:
        frame = tk.Frame(self.root, padx=12, pady=12)
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="SPD Template:").grid(row=0, column=0, sticky="w")
        template_menu = ttk.Combobox(
            frame,
            textvariable=self.template_var,
            values=[t.name for t in DEFAULT_TEMPLATES],
            state="readonly",
            width=40,
        )
        template_menu.grid(row=0, column=1, columnspan=3, sticky="w")
        template_menu.bind("<<ComboboxSelected>>", self._on_template_selected)

        tk.Label(frame, text="CPU Memory Controller:").grid(row=1, column=0, sticky="w", pady=(12, 0))
        ttk.Combobox(frame, values=CPU_OPTIONS, textvariable=self.cpu_var, state="readonly").grid(row=1, column=1, sticky="w", pady=(12, 0))

        tk.Label(frame, text="H Rank (Height):").grid(row=2, column=0, sticky="w", pady=(8, 0))
        ttk.Combobox(frame, values=H_RANK_OPTIONS, textvariable=self.h_rank_var, state="readonly").grid(row=2, column=1, sticky="w", pady=(8, 0))

        tk.Label(frame, text="R Rank:").grid(row=3, column=0, sticky="w", pady=(8, 0))
        ttk.Combobox(frame, values=R_RANK_OPTIONS, textvariable=self.r_rank_var, state="readonly").grid(row=3, column=1, sticky="w", pady=(8, 0))

        tk.Label(frame, text="Module Type:").grid(row=4, column=0, sticky="w", pady=(8, 0))
        ttk.Combobox(frame, values=MODULE_TYPE_OPTIONS, textvariable=self.module_type_var, state="readonly").grid(row=4, column=1, sticky="w", pady=(8, 0))

        tk.Label(frame, text="Capacity (GB):").grid(row=1, column=2, sticky="w", pady=(12, 0))
        tk.Spinbox(frame, from_=1, to=128, textvariable=self.capacity_var, width=10).grid(row=1, column=3, sticky="w", pady=(12, 0))

        tk.Label(frame, text="Speed (MT/s):").grid(row=2, column=2, sticky="w", pady=(8, 0))
        tk.Spinbox(frame, from_=800, to=6400, increment=100, textvariable=self.speed_var, width=10).grid(row=2, column=3, sticky="w", pady=(8, 0))

        tk.Label(frame, text="Module Side:").grid(row=3, column=2, sticky="w", pady=(8, 0))
        ttk.Combobox(frame, values=MODULE_SIDE_OPTIONS, textvariable=self.side_var, state="readonly").grid(row=3, column=3, sticky="w", pady=(8, 0))

        tk.Label(frame, text="Status:").grid(row=5, column=0, sticky="w", pady=(16, 0))
        tk.Label(frame, textvariable=self.status_var, foreground="darkgreen").grid(row=5, column=1, columnspan=3, sticky="w", pady=(16, 0))

        generate_button = tk.Button(frame, text="Generate SPD Bytes", width=18, command=self.generate_spd)
        generate_button.grid(row=6, column=0, pady=(18, 0), sticky="w")

        save_button = tk.Button(frame, text="Save SPD File", width=18, command=self.save_spd_file)
        save_button.grid(row=6, column=1, pady=(18, 0), sticky="w")

        tk.Label(frame, text="Generated SPD Preview:").grid(row=7, column=0, columnspan=4, sticky="w", pady=(16, 0))
        self.preview = tk.Text(frame, width=72, height=16, wrap="none")
        self.preview.grid(row=8, column=0, columnspan=4, pady=(4, 0))

        self.spd_bytes = bytes(256)

    def _load_template(self, template: SpdTemplate) -> None:
        self.cpu_var.set(template.cpu)
        self.h_rank_var.set(template.h_rank)
        self.r_rank_var.set(template.r_rank)
        self.speed_var.set(template.speed_mts)
        self.capacity_var.set(template.capacity_gb)
        self.side_var.set(template.side)
        self.module_type_var.set(template.module_type)
        self.status_var.set(f"Loaded template '{template.name}'")
        self._render_preview()

    def _on_template_selected(self, _: tk.Event) -> None:
        chosen = self.template_var.get()
        for template in DEFAULT_TEMPLATES:
            if template.name == chosen:
                self._load_template(template)
                return

    def generate_spd(self) -> None:
        try:
            self.spd_bytes = build_spd_bytes(
                module_type=self.module_type_var.get(),
                cpu_type=self.cpu_var.get(),
                h_rank=self.h_rank_var.get(),
                r_rank=self.r_rank_var.get(),
                capacity_gb=int(self.capacity_var.get()),
                speed_mts=int(self.speed_var.get()),
                side=self.side_var.get(),
            )
            self._render_preview()
            self.status_var.set("SPD bytes generated successfully.")
        except Exception as exc:
            messagebox.showerror("Generation Error", f"Failed to generate SPD data: {exc}")
            self.status_var.set("Generation failed.")

    def save_spd_file(self) -> None:
        if not self.spd_bytes or len(self.spd_bytes) != 256:
            self.generate_spd()

        filename = filedialog.asksaveasfilename(
            title="Save SPD File",
            defaultextension=".bin",
            filetypes=[("Binary SPD file", ".bin"), ("All files", "*")],
            initialfile="module_spd.bin",
        )
        if not filename:
            return

        try:
            with open(filename, "wb") as fp:
                fp.write(self.spd_bytes)
            self.status_var.set(f"SPD file saved to {os.path.basename(filename)}")
            messagebox.showinfo("Saved", f"Saved 256-byte SPD file to:\n{filename}")
        except OSError as exc:
            messagebox.showerror("Save Error", f"Unable to write SPD file: {exc}")
            self.status_var.set("Save failed.")

    def _render_preview(self) -> None:
        self.preview.delete("1.0", "end")
        if not self.spd_bytes or len(self.spd_bytes) != 256:
            return

        byts = self.spd_bytes
        lines = []
        for row in range(16):
            pos = row * 16
            chunk = byts[pos : pos + 16]
            hex_values = " ".join(f"{b:02X}" for b in chunk)
            lines.append(f"{pos:03X}: {hex_values}")
        self.preview.insert("1.0", "\n".join(lines))


if __name__ == "__main__":
    root = tk.Tk()
    app = SpdGeneratorApp(root)
    root.mainloop()
