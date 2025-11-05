import tkinter as tk

root = tk.Tk()
root.title("ระบบแสดงเส้นทางรถ")
root.geometry("1100x560")
root.configure(bg="#111")

canvas = tk.Canvas(root, width=1050, height=370, bg="#111", highlightthickness=0)
canvas.pack(pady=20)

# === สีหลัก ===
COLOR_NORMAL = "#d1d1d1"
COLOR_STATION = "#999999"
COLOR_ACTIVE = "#ff4040"
COLOR_BORDER = "#FFFFFF"

# === เส้นทาง (พิกัด) ===
sections = {
    "A1": (50, 250, 150, 250),
    "A2": (170, 250, 270, 250),
    "A3": (290, 250, 390, 250),
    "B1": (370, 230, 420, 150),
    "S2": (440, 150, 540, 150),
    "B2": (560, 150, 610, 230),
    "S1": (410, 250, 580, 250),
    "A4": (600, 250, 700, 250),
    "A5": (720, 250, 820, 250),
    "A6": (840, 250, 940, 250),
}

# วาดเส้น + กรอบ
lines = {}
for name, (x1, y1, x2, y2) in sections.items():
    color = COLOR_STATION if name in ("S1", "S2") else COLOR_NORMAL
    canvas.create_line(x1, y1, x2, y2, fill=COLOR_BORDER, width=20, capstyle=tk.ROUND)
    line = canvas.create_line(x1, y1, x2, y2, fill=color, width=14, capstyle=tk.ROUND)
    lines[name] = line
    text_y = (min(y1, y2) - 20) if name in ("B1", "B2", "S2") else (y1 - 20)
    canvas.create_text((x1 + x2) / 2, text_y, text=name, fill="white", font=("Arial", 10, "bold"))

# ========== สถานะระบบ ==========
running = False
occupied = {"S1": False, "S2": False}
arrival_queue = []

def base_color_of(name: str) -> str:
    return COLOR_STATION if name in ("S1", "S2") else COLOR_NORMAL

def reset_colors():
    """รีเซ็ตสีทั้งหมด แต่ 'คงสีแดง' ไว้ที่สถานีที่มีรถอยู่"""
    for n, l in lines.items():
        if n in ("S1", "S2") and occupied.get(n, False):
            canvas.itemconfig(l, fill=COLOR_ACTIVE)   # สถานีที่ยังมีรถ = แดงค้าง
        else:
            canvas.itemconfig(l, fill=base_color_of(n))

def run_path(path, keep_last_red=True, on_finish=None):
    """วิ่งตาม path; reset เฉพาะส่วนที่ไม่ใช่สถานีที่ถูกครองอยู่"""
    global running
    if running:
        return
    reset_colors()                 # จะไม่ล้างแดงของ S1/S2 ที่ occupied
    running = True

    def step(i=0):
        global running
        if i >= len(path):
            running = False
            if callable(on_finish):
                on_finish()
            return

        sec = path[i]
        is_last = (i == len(path) - 1)
        end_col = COLOR_ACTIVE if (is_last and keep_last_red) else base_color_of(sec)

        # กระพริบแล้วไปขั้นถัดไป
        def _next(): step(i + 1)
        current_color = canvas.itemcget(lines[sec], "fill")
        # ทำให้ section ปัจจุบันกระพริบสลับกับ end_col
        def toggle(n=6):
            new_color = COLOR_ACTIVE if canvas.itemcget(lines[sec], "fill") != COLOR_ACTIVE else end_col
            canvas.itemconfig(lines[sec], fill=new_color)
            if n > 0:
                root.after(200, toggle, n-1)
            else:
                canvas.itemconfig(lines[sec], fill=end_col)
                root.after(120, _next)
        toggle()

    step()

# ========== ปุ่มมุมโค้งสีขาว ==========
class RoundedButton(tk.Canvas):
    def __init__(self, master, text, command=None,
                 width=180, height=46, radius=18,
                 bg="#ffffff", fg="#111111",
                 hover_bg="#f2f2f2", active_bg="#e6e6e6",
                 font=("Arial", 12, "bold"), **kwargs):
        super().__init__(master, width=width, height=height, bg=master["bg"],
                         highlightthickness=0, bd=0, **kwargs)
        self.command = command
        self.bg, self.fg = bg, fg
        self.hover_bg, self.active_bg = hover_bg, active_bg
        self.radius = radius
        self.font = font
        self.label_text = text
        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _rounded_rect(self, x1, y1, x2, y2, r, **kw):
        self.create_arc(x1, y1, x1+2*r, y1+2*r, start=90,  extent=90, style="pieslice", **kw)
        self.create_arc(x2-2*r, y1, x2, y1+2*r, start=0,   extent=90, style="pieslice", **kw)
        self.create_arc(x2-2*r, y2-2*r, x2, y2, start=270, extent=90, style="pieslice", **kw)
        self.create_arc(x1, y2-2*r, x1+2*r, y2, start=180, extent=90, style="pieslice", **kw)
        self.create_rectangle(x1+r, y1, x2-r, y2, **kw)
        self.create_rectangle(x1, y1+r, x2, y2-r, **kw)

    def _draw(self, fill=None):
        self.delete("all")
        w, h = int(self["width"]), int(self["height"])
        r = min(self.radius, h // 2 - 1)
        fill = fill or self.bg
        self._rounded_rect(3, 5, w-1, h-1, r, fill="#000000", outline="", stipple="gray25")
        self._rounded_rect(1, 1, w-3, h-5, r, fill=fill, outline="")
        self.text_id = self.create_text(w//2, h//2-2, text=self.label_text, fill=self.fg, font=self.font)
        self.tag_raise(self.text_id)

    def _set_bg(self, color): self._draw(fill=color)
    def _on_enter(self, _): self._set_bg(self.hover_bg)
    def _on_leave(self, _): self._set_bg(self.bg)
    def _on_press(self, _): self._set_bg(self.active_bg)
    def _on_release(self, _):
        self._set_bg(self.hover_bg)
        if callable(self.command): self.command()

# ---------- ส่วนควบคุม ----------
controls = tk.Frame(root, bg="#111")
controls.pack(pady=6)

dest_var = tk.StringVar(value="S1")

def make_radio(parent, txt, val):
    rb = tk.Radiobutton(
        parent, text=txt, variable=dest_var, value=val,
        indicatoron=0, width=10, padx=10, pady=6,
        bg="#ffffff", fg="#111111", selectcolor="#e6e6e6",
        font=("Arial", 11, "bold"), bd=0, relief="flat", cursor="hand2",
        activebackground="#e6e6e6", activeforeground="#111111"
    )
    rb.pack(side="left", padx=8)
    return rb

make_radio(controls, "จอด S1", "S1")
make_radio(controls, "จอด S2", "S2")

btn_frame = tk.Frame(root, bg="#111")
btn_frame.pack(pady=10)

# ---------- ปุ่มกด ----------
def call_pressed():
    """เรียกรถเข้ามาจอดตามสถานีที่เลือก (ถ้าสถานีนั้นว่าง)"""
    global occupied, arrival_queue
    dest = dest_var.get()
    if occupied[dest]:       # มีรถจอดอยู่แล้วในสถานีนั้น เรียกไม่ได้
        return
    # กำหนดเส้นทาง
    path = ["A1", "A2"  , "A3", "B1", "S2"] if dest == "S2" else ["A1", "A2", "A3", "S1"]

    def after_arrive():
        occupied[dest] = True
        arrival_queue.append(dest)  # จดคิวเข้าก่อน-ออกก่อน
        reset_colors()
    run_path(path, keep_last_red=True, on_finish=after_arrive)

def release_pressed():
    """ปล่อยรถออก: ขบวนที่มาถึงก่อนออกก่อน (FIFO)"""
    global occupied, arrival_queue
    if not arrival_queue:
        return  # ไม่มีรถในระบบ

    origin = arrival_queue[0]  # สถานีที่เข้ามาก่อนสุด
    path = ["S2", "B2", "A4", "A5", "A6"] if origin == "S2" else ["S1", "A4", "A5", "A6"]

    def after_release():
        occupied[origin] = False
        arrival_queue.pop(0)  # ออกจากคิว
        reset_colors()        # A6 ไม่ค้างแดง

    run_path(path, keep_last_red=False, on_finish=after_release)

RoundedButton(btn_frame, "🚗 เรียกรถ", command=call_pressed).pack(side="left", padx=18)
RoundedButton(btn_frame, "🚦 ปล่อยรถ", command=release_pressed).pack(side="left", padx=18)

root.mainloop()
