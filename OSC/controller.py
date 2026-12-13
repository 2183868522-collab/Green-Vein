"""Cyber Green Veins · 赛博绿脉 — three light inputs over local OSC/UDP."""

import socket
import struct
import tkinter as tk
from tkinter import font, ttk


TARGET = ("127.0.0.1", 9013)
INTERVAL_MS = 50
STAGES = (
    ("Root  根", (100, 0, 0)),
    ("Stem  茎", (100, 100, 0)),
    ("Leaf  叶", (100, 100, 100)),
    ("Reset  归零", (0, 0, 0)),
)

BG, SURFACE, HOVER = "#101a18", "#20312d", "#304a41"
TEXT, MUTED, ACCENT = "#eef5e9", "#a2b9b0", "#afe273"


def osc_string(text):
    """OSC strings include a NUL and end on a four-byte boundary."""
    data = text.encode("ascii") + b"\0"
    return data + b"\0" * (-len(data) % 4)


LIGHT = osc_string("/cgv/light") + osc_string(",fff")
AUTO = osc_string("/cgv/auto") + osc_string(",i") + struct.pack(">i", 1)


class Slider(tk.Canvas):
    """A keyboard-accessible slider with a point-scaled track and handle."""

    def __init__(self, parent, value, pt):
        super().__init__(parent, width=pt(150), height=pt(29), bg=BG,
                         highlightthickness=1, highlightbackground=BG,
                         highlightcolor=MUTED, takefocus=True, cursor="hand2")
        self.value = value
        self.radius = pt(5)
        self.enabled = True
        self.bind("<Configure>", self.draw)
        self.bind("<Button-1>", self.drag)
        self.bind("<B1-Motion>", self.drag)
        self.bind("<KeyPress>", self.adjust)

    def draw(self, event=None):
        self.delete("all")
        r = self.radius
        left, right = r + 3, self.winfo_width() - r - 3
        y = self.winfo_height() / 2
        x = left + (right - left) * self.value.get() / 100
        tint = ACCENT if self.enabled else HOVER
        self.create_line(left, y, right, y, fill=SURFACE, width=r, capstyle="round")
        if x > left:
            self.create_line(left, y, x, y, fill=tint, width=r, capstyle="round")
        self.create_oval(x - r, y - r, x + r, y + r, fill=tint, outline="")
        self.create_oval(x - r/3, y - r/3, x + r/3, y + r/3, fill=BG, outline="")

    def drag(self, event):
        if self.enabled:
            self.focus_set()
            inset = self.radius + 3
            fraction = (event.x - inset) / max(1, self.winfo_width() - 2 * inset)
            self.value.set(round(100 * min(1, max(0, fraction))))

    def adjust(self, event):
        if self.enabled:
            step = 10 if event.state & 1 else 1
            delta = {"Left": -step, "Right": step, "Up": step, "Down": -step,
                     "Home": -100, "End": 100}.get(event.keysym)
            if delta is not None:
                self.value.set(min(100, max(0, self.value.get() + delta)))
                return "break"


class Controller:
    def __init__(self, root):
        self.root = root
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setblocking(False)
        self.automatic = False
        self.values = [tk.IntVar(value=x) for x in STAGES[0][1]]
        self.sliders, self.readouts = [], []
        self.stages = []
        root.title("Cyber Green Veins  ·  赛博绿脉")
        root.configure(bg=BG)

        def pt(points):
            return round(points * root.winfo_fpixels("1p"))

        family = font.nametofont("TkDefaultFont").actual("family")
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TButton", font=(family, 10), padding=(pt(7), pt(6)),
                        anchor="center", borderwidth=0, relief="flat", width=0,
                        background=SURFACE, foreground=TEXT, focuscolor=MUTED)
        style.map("TButton", background=[("pressed", HOVER), ("active", HOVER)])
        style.configure("Selected.TButton", background=ACCENT, foreground=BG)
        style.map("Selected.TButton", background=[("active", "#c4f28d")])

        panel = tk.Frame(root, bg=BG, padx=pt(15), pady=pt(13))
        panel.pack(fill="both", expand=True)
        panel.columnconfigure(1, weight=1)
        tk.Label(panel, text="Cyber Green Veins", fg=TEXT, bg=BG,
                 font=(family, 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        tk.Label(panel, text="赛博绿脉", fg=ACCENT, bg=BG,
                 font=(family, 11)).grid(row=0, column=2, sticky="e")

        modes = tk.Frame(panel, bg=BG)
        modes.grid(row=1, column=0, columnspan=3, sticky="ew", pady=pt(11))
        self.manual = ttk.Button(modes, text="Manual  手动", command=lambda: self.mode(False))
        self.auto = ttk.Button(modes, text="Auto loop  自动循环", command=lambda: self.mode(True))
        for i, button in enumerate((self.manual, self.auto)):
            modes.columnconfigure(i, weight=1, uniform="mode")
            button.grid(row=0, column=i, sticky="ew", padx=pt(1))

        for i, value in enumerate(self.values):
            row = i + 2
            tk.Label(panel, text=STAGES[i][0], fg=TEXT, bg=BG,
                     font=(family, 10)).grid(row=row, column=0, sticky="w")
            slider = Slider(panel, value, pt)
            slider.grid(row=row, column=1, sticky="ew", padx=pt(9))
            self.sliders.append(slider)
            readout = tk.Label(panel, font=(family, 10, "bold"), width=5,
                               anchor="e", fg=ACCENT, bg=BG)
            readout.grid(row=row, column=2, sticky="e")
            self.readouts.append(readout)
            value.trace_add("write", self.refresh)

        presets = tk.Frame(panel, bg=BG)
        presets.grid(row=5, column=0, columnspan=3, sticky="ew", pady=pt(11))
        for i, (name, values) in enumerate(STAGES):
            presets.columnconfigure(i, weight=1, uniform="stage")
            button = ttk.Button(presets, text=name, command=lambda v=values: self.preset(v))
            button.grid(row=0, column=i, sticky="ew", padx=pt(1))
            self.stages.append(button)

        footer = tk.Frame(panel, bg=BG)
        footer.grid(row=6, column=0, columnspan=3, sticky="ew")
        tk.Label(footer, text=f"OSC    {TARGET[0]}:{TARGET[1]}    20 Hz", bg=BG,
                 fg=MUTED, font=(family, 9)).pack(side="left", padx=(0, pt(8)))
        self.status = tk.Label(footer, text="Sending  发送中", bg=BG, fg=MUTED, font=(family, 9))
        self.status.pack(side="right")
        self.mode(False)
        root.update_idletasks()
        root.minsize(root.winfo_reqwidth(), root.winfo_reqheight())
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.send()

    def mode(self, automatic):
        self.automatic = automatic
        for slider in self.sliders:
            slider.enabled = not automatic
            slider.configure(takefocus=not automatic, cursor="" if automatic else "hand2")
        self.manual.configure(style="TButton" if automatic else "Selected.TButton")
        self.auto.configure(style="Selected.TButton" if automatic else "TButton")
        self.refresh()

    def preset(self, levels):
        for value, level in zip(self.values, levels):
            value.set(level)
        self.mode(False)

    def refresh(self, *_):
        levels = tuple(v.get() for v in self.values)
        for slider, readout, level in zip(self.sliders, self.readouts, levels):
            slider.draw()
            readout.configure(text="—" if self.automatic else f"{level}%")
        for button, (_, preset) in zip(self.stages, STAGES):
            selected = not self.automatic and levels == preset
            button.configure(style="Selected.TButton" if selected else "TButton")
        if self.automatic:
            self.packet = AUTO
        else:
            self.packet = LIGHT + struct.pack(">fff", *(level / 100 for level in levels))

    def send(self):
        # UDP has no acknowledgment. This indicator only reports local send errors.
        try:
            self.sock.sendto(self.packet, TARGET)
            status, color = "Sending  发送中", MUTED
        except OSError:
            status, color = "Error  发送失败", "#ffab90"
        if self.status.cget("text") != status:
            self.status.configure(text=status, fg=color)
        self.job = self.root.after(INTERVAL_MS, self.send)

    def close(self):
        self.root.after_cancel(self.job)
        self.sock.close()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    controller = Controller(window)
    window.mainloop()
