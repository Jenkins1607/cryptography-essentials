import queue
import random
import threading
import tkinter as tk

from RSA.rsa import RSA

# ---------- Палитра: Hotline Miami / Retrowave ----------
BG       = "#0a0a1a"
PANEL    = "#12102a"
BOX      = "#070714"
GRID     = "#2a1650"
MAGENTA  = "#ff2a6d"
CYAN     = "#05d9e8"
YELLOW   = "#f7b731"
GREEN    = "#39ff14"
RED      = "#ff2a4d"
PURPLE   = "#b967ff"
TEXT     = "#e0e0e0"
MUTED    = "#8a86a8"
WHITE    = "#ffffff"

# ---------- Шрифты ----------
FONT_TITLE   = ("Courier New", 34, "bold")
FONT_H       = ("Courier New", 17, "bold")
FONT_NAME    = ("Courier New", 17, "bold")
FONT_BLOCK   = ("Courier New", 15)
FONT_SMALL   = ("Courier New", 14)
FONT_NUM_BIG = ("Courier New", 22, "bold")
FONT_STATUS  = ("Courier New", 44, "bold")
FONT_TILE    = ("Courier New", 28, "bold")
FONT_RESULT  = ("Courier New", 22, "bold")

WRAP = 780
HEADER_H = 170

# ---------- Алфавит (такой же, как в шифровании) ----------
ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
BASE = len(ALPHABET) + 1          # 34 (с пробелом)
SPACE_CODE = BASE - 1             # 33


# ---------- Математика и данные ----------
def block_size_for(n: int) -> int:
    k = 0
    while BASE ** (k + 1) <= n:
        k += 1
    return k


def decode_number(m: int, length: int) -> str:
    chars = []
    for _ in range(length):
        code = m % BASE
        chars.append(" " if code == SPACE_CODE else ALPHABET[code])
        m //= BASE
    return "".join(reversed(chars))


def build_steps(cipher, d, n, total_len):
    bs = block_size_for(n)
    steps = []
    for i, c in enumerate(cipher):
        m = pow(c, d, n)
        length = min(bs, total_len - i * bs)
        steps.append({"idx": i + 1, "c": c, "m": m,
                      "chars": decode_number(m, length)})
    return steps


def short(num, head=36, tail=12) -> str:
    s = str(num)
    if len(s) <= head + tail + 3:
        return s
    return f"{s[:head]}…{s[-tail:]}"


def get_private_params(rsa):
    priv = getattr(rsa, "priv", None)
    if isinstance(priv, dict):
        d = priv.get("d", getattr(rsa, "d", None))
        p = priv.get("p", getattr(rsa, "p", None))
        q = priv.get("q", getattr(rsa, "q", None))
    else:
        d = getattr(rsa, "d", None)
        p = getattr(rsa, "p", None)
        q = getattr(rsa, "q", None)

    phi = (p - 1) * (q - 1) if p and q else None
    return {"d": d, "p": p, "q": q, "phi": phi}


def lerp_hex(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- Виджеты ----------
class RetroHeader(tk.Canvas):
    """Шапка: градиент, сетка, солнце, сканлайны и заголовок с тенью."""

    def __init__(self, parent, title, subtitle):
        super().__init__(parent, height=HEADER_H, bg=BG, highlightthickness=0)
        self.title_text = title
        self.subtitle = subtitle
        self.bind("<Configure>", lambda e: self.draw())

    def draw(self):
        self.delete("all")
        w = max(self.winfo_width(), 300)
        h = HEADER_H

        for y in range(h):
            self.create_line(0, y, w, y, fill=lerp_hex(BG, "#2b0d4d", y / h))

        # Сетка «пола»
        for y in (132, 142, 154, 168):
            self.create_line(0, y, w, y, fill=GRID)
        for x in range(-600, w + 601, 90):
            self.create_line(w / 2, 130, x, h, fill=GRID)

        # Солнце: магента снизу, жёлтое сверху, полосы
        cx, cy, r = w - 150, 80, 62
        self.create_oval(cx - r, cy - r, cx + r, cy + r, fill=MAGENTA, outline="")
        self.create_arc(cx - r, cy - r, cx + r, cy, start=0, extent=180,
                        fill=YELLOW, outline="", style="pieslice")
        for i in range(4):
            y = cy + 12 + i * 12
            self.create_rectangle(cx - r - 2, y, cx + r + 2, y + 2 + i,
                                  fill="#14082e", outline="")

        # Сканлайны
        for y in range(0, h, 3):
            self.create_line(0, y, w, y, fill="#05050d")

        # Заголовок с тенью
        self.create_text(33, 65, text=self.title_text, anchor="w",
                         fill=CYAN, font=FONT_TITLE)
        self.create_text(30, 62, text=self.title_text, anchor="w",
                         fill=MAGENTA, font=FONT_TITLE)
        self.create_text(32, 122, text=self.subtitle, anchor="w",
                         fill=CYAN, font=FONT_SMALL)


class NeonBar(tk.Canvas):
    """Заполняющаяся неоновая полоса прогресса."""

    def __init__(self, parent, color=CYAN, width=560, height=24):
        super().__init__(parent, width=width, height=height, bg=BOX,
                         highlightthickness=2, highlightbackground=color)
        self.w = width
        self.h = height
        self.color = color
        self.set(0)

    def set(self, frac):
        self.delete("all")
        fw = int(self.w * frac)
        if fw > 0:
            self.create_rectangle(0, 0, fw, self.h, fill=self.color, outline="")
            for x in range(0, fw, 14):
                self.create_line(x + 12, 0, x + 12, self.h, fill=BOX)


def neon_panel(parent, title, color=MAGENTA):
    outer = tk.Frame(parent, bg=PANEL, highlightthickness=2,
                     highlightbackground=color, highlightcolor=color)
    outer.pack(fill="x", pady=14)
    tk.Label(outer, text=f" ▌ {title.upper()} ", bg=color, fg=BG,
             font=FONT_H, anchor="w").pack(fill="x")
    body = tk.Frame(outer, bg=PANEL, padx=18, pady=14)
    body.pack(fill="x")
    return body


def typewriter(root, label, full, accent, color, done=None, delay=10):
    """Печать с мигающим курсором в цвете акцента."""
    label.config(fg=accent)

    def tick(i=0):
        if i < len(full):
            label.config(text=full[:i + 1] + "█")
            root.after(delay, tick, i + 1)
        else:
            label.config(text=full, fg=color)
            if done:
                done()

    tick()


def get_adaptive_font(text, base_size=22, min_size=14, max_chars=25):
    """Возвращает шрифт меньшего размера, если текст слишком длинный."""
    if len(text) > max_chars:
        # Уменьшаем размер пропорционально длине
        new_size = max(min_size, base_size - (len(text) - max_chars))
        return ("Courier New", int(new_size), "bold")
    return ("Courier New", base_size, "bold")


def make_block(parent, text, color=TEXT, font=None,
               animate=False, root=None, accent=CYAN):
    # Если шрифт не передан, используем адаптивный для длинных текстов
    if font is None:
        font = get_adaptive_font(text)
    
    holder = tk.Frame(parent, bg=accent, padx=2, pady=2)
    holder.pack(fill="x", pady=(12, 0))
    label = tk.Label(holder, text="" if animate else text, bg=BOX,
                     fg=color, font=font, justify="left", anchor="w",
                     wraplength=WRAP, padx=14, pady=12)
    label.pack(fill="x")
    if animate and root is not None:
        typewriter(root, label, text, accent, color)
    return label


def stat_cell(parent, label, value, color, big=FONT_NUM_BIG):
    cell = tk.Frame(parent, bg=PANEL, highlightthickness=2,
                    highlightbackground=color, padx=16, pady=10)
    cell.pack(side="left", fill="both", expand=True, padx=8)
    tk.Label(cell, text=label, bg=PANEL, fg=MUTED,
             font=FONT_SMALL).pack(anchor="w")
    tk.Label(cell, text=value, bg=PANEL, fg=color, font=big).pack(anchor="w")


def kv_row(parent, key, value, key_color=TEXT, val_color=TEXT, full=False):
    row = tk.Frame(parent, bg=PANEL)
    row.pack(fill="x", pady=3)
    tk.Label(row, text=f"{key:<6}= ", bg=PANEL, fg=key_color,
             font=FONT_SMALL).pack(side="left")
    shown = str(value) if full else short(value, 36, 14)
    tk.Label(row, text=shown, bg=PANEL, fg=val_color, font=FONT_SMALL,
             justify="left", anchor="w", wraplength=WRAP - 80).pack(
                 side="left", fill="x")


def add_tile(row, ch, color, root):
    """Буква-плитка с глитч-вспышкой."""
    shown = "␠" if ch == " " else ch
    t = tk.Label(row, text=shown, bg=WHITE, fg=BG, font=FONT_TILE,
                 padx=12, pady=4, highlightthickness=2,
                 highlightbackground=color)
    t.pack(side="left", padx=4, pady=4)

    frames = [
        (WHITE, BG, 0),
        (color, BOX, random.choice([-2, 2])),
        (BOX, color, 0),
    ]

    def play(i=0):
        if i < len(frames) and t.winfo_exists():
            bg, fg, jitter = frames[i]
            t.config(bg=bg, fg=fg, pady=4 + jitter)
            root.after(70, play, i + 1)

    play()


# ---------- Визуализация расшифровки ----------
def run_decrypt_viz(parent, root, steps, params, n, final_text, ok):
    color = GREEN if ok else RED

    tk.Label(parent, text="СЕКРЕТНЫЕ ПАРАМЕТРЫ", bg=PANEL, fg=PURPLE,
             font=FONT_H).pack(anchor="w")
    kv_row(parent, "p", params["p"], PURPLE, PURPLE, full=True)
    kv_row(parent, "q", params["q"], PURPLE, PURPLE, full=True)
    kv_row(parent, "φ(n)", params["phi"], PURPLE, PURPLE, full=True)
    kv_row(parent, "d", params["d"], PURPLE, PURPLE)
    kv_row(parent, "n", n, CYAN, CYAN)

    tk.Label(parent, text="КОНВЕЙЕР:  c  ►  c^d mod n  ►  m  ►  буквы",
             bg=PANEL, fg=CYAN, font=FONT_SMALL).pack(anchor="w", pady=(14, 6))

    cards_box = tk.Frame(parent, bg=PANEL)
    cards_box.pack(fill="x")
    final_box = tk.Frame(parent, bg=PANEL)
    final_box.pack(fill="x", pady=(14, 0))

    W = 32

    def run_block(k):
        if k >= len(steps):
            finish()
            return
        s = steps[k]

        card = tk.Frame(cards_box, bg=BOX, highlightthickness=2,
                        highlightbackground=YELLOW, padx=16, pady=12)
        card.pack(fill="x", pady=8)

        tk.Label(card, text=f"BLOCK {s['idx']:02d} / {len(steps):02d}",
                 bg=BOX, fg=CYAN, font=FONT_H).pack(anchor="w")

        c_lbl = tk.Label(card, text="", bg=BOX, fg=YELLOW, font=FONT_BLOCK,
                         justify="left", anchor="w", wraplength=WRAP - 60)
        c_lbl.pack(anchor="w", pady=(8, 0))

        bar_row = tk.Frame(card, bg=BOX)
        bar_row.pack(anchor="w", pady=(10, 0))
        bar = NeonBar(bar_row, color=CYAN, width=520, height=22)
        bar.pack(side="left")
        pct = tk.Label(bar_row, text="  0%", bg=BOX, fg=CYAN, font=FONT_SMALL)
        pct.pack(side="left")

        m_lbl = tk.Label(card, text="", bg=BOX, fg=GREEN, font=FONT_BLOCK,
                         justify="left", anchor="w", wraplength=WRAP - 60)

        tiles = tk.Frame(card, bg=BOX)
        tiles.pack(anchor="w", pady=(10, 0))

        def progress(i=0):
            frac = i / W
            bar.set(frac)
            pct.config(text=f"{int(frac * 100):3d}%")
            if i < W:
                root.after(30, progress, i + 1)
            else:
                m_lbl.pack(anchor="w", pady=(8, 0))
                typewriter(root, m_lbl, f"m = {short(s['m'])}", GREEN, GREEN,
                           done=lambda: reveal(0))

        def reveal(j=0):
            if j < len(s["chars"]):
                add_tile(tiles, s["chars"][j], color, root)
                root.after(200, reveal, j + 1)
            else:
                root.after(400, run_block, k + 1)

        typewriter(root, c_lbl, f"c = {short(s['c'])}", YELLOW, YELLOW,
                   done=lambda: progress(0))

    def finish():
        tk.Label(final_box, text="РЕЗУЛЬТАТ", bg=PANEL, fg=color,
                 font=FONT_H).pack(anchor="w")
        res = tk.Label(final_box, text="", bg=BOX, fg=color, font=FONT_RESULT,
                       justify="left", anchor="w", wraplength=WRAP,
                       padx=16, pady=12, highlightthickness=2,
                       highlightbackground=color)
        res.pack(anchor="w", fill="x", pady=(8, 0))

        msg = ("ACCESS GRANTED: расшифровка совпадает с исходным текстом"
               if ok else
               "ACCESS DENIED: расшифровка НЕ совпадает с исходным текстом")

        def show_msg():
            tk.Label(final_box, text=msg, bg=PANEL, fg=color,
                     font=FONT_SMALL).pack(anchor="w", pady=(10, 0))

        typewriter(root, res, final_text, color, color, done=show_msg)

    root.after(400, run_block, 0)


# ---------- Сборка результатов ----------
def build_results(content, rsa, cipher, restored, ok, n, name, root,
                  steps, params):
    stats = tk.Frame(content, bg=BG)
    stats.pack(fill="x", pady=(0, 6))
    stat_cell(stats, "BITS(n)", str(n.bit_length()), CYAN)
    stat_cell(stats, "BLOCKS", str(len(cipher)), YELLOW)
    stat_cell(stats, "STATUS", "PASS" if ok else "FAIL",
              GREEN if ok else RED, big=FONT_STATUS)

    body = neon_panel(content, "Ввод // ФИО", MAGENTA)
    # Используем адаптивный шрифт и убираем лишние пробелы
    clean_name = name.replace("  ", " ")  # убираем двойные пробелы если есть
    make_block(body, clean_name, color=MAGENTA, 
               font=get_adaptive_font(clean_name, base_size=20, max_chars=28),
               animate=True, root=root, accent=MAGENTA)

    body = neon_panel(content, "Ключевой материал", CYAN)
    tk.Label(body, text="ОТКРЫТЫЕ", bg=PANEL, fg=CYAN,
             font=FONT_H).pack(anchor="w")
    kv_row(body, "e", rsa.pub["e"], CYAN, CYAN, full=True)
    kv_row(body, "n", n, CYAN, CYAN)
    tk.Label(body, text="СЕКРЕТНЫЕ", bg=PANEL, fg=PURPLE,
             font=FONT_H).pack(anchor="w", pady=(14, 0))
    kv_row(body, "p", params["p"], PURPLE, PURPLE, full=True)
    kv_row(body, "q", params["q"], PURPLE, PURPLE, full=True)
    kv_row(body, "φ(n)", params["phi"], PURPLE, PURPLE, full=True)
    kv_row(body, "d", params["d"], PURPLE, PURPLE)

    body = neon_panel(content, "Шифртекст // блоки", YELLOW)
    cipher_text = "\n".join(f"{i + 1:>3} │ {c}" for i, c in enumerate(cipher))
    make_block(body, cipher_text, color=YELLOW, accent=YELLOW)

    color = GREEN if ok else RED
    body = neon_panel(content, "Трассировка расшифровки", color)
    run_decrypt_viz(body, root, steps, params, n, restored, ok)


def show_window(name: str, bits: int = 2048, e: int = 65537):
    root = tk.Tk()
    root.title("RSA // DECRYPTOR")
    root.attributes('-fullscreen', True)
    
    def exit_fullscreen(event=None):
        root.attributes('-fullscreen', False)
    
    root.bind('<Escape>', exit_fullscreen)
    root.configure(bg=BG)

    # ----- Шапка -----
    header = RetroHeader(root, "RSA//CRYPT",
                         f"> session: key_size={bits}b  ·  e={e}  ·  decrypt trace")
    header.pack(fill="x")

    # ----- Canvas + Scrollbar -----
    outer = tk.Frame(root, bg=BG)
    outer.pack(fill="both", expand=True)

    canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
    scrollbar = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    content = tk.Frame(canvas, bg=BG, padx=28)
    window_id = canvas.create_window((0, 0), window=content, anchor="nw")

    content.bind("<Configure>",
                 lambda ev: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>",
                lambda ev: canvas.itemconfig(window_id, width=ev.width))

    # ----- Колёсико и тачпад -----
    def on_wheel(ev):
        if ev.num == 4:
            canvas.yview_scroll(-1, "units")
        elif ev.num == 5:
            canvas.yview_scroll(1, "units")
        elif ev.delta:
            steps_n = -ev.delta if abs(ev.delta) < 10 else -int(ev.delta / 120)
            if steps_n == 0:
                steps_n = -1 if ev.delta > 0 else 1
            canvas.yview_scroll(steps_n, "units")

    root.bind_all("<MouseWheel>", on_wheel)
    root.bind_all("<Button-4>", on_wheel)
    root.bind_all("<Button-5>", on_wheel)

    # ----- Индикатор загрузки -----
    loading_box = tk.Frame(content, bg=PANEL, highlightthickness=2,
                           highlightbackground=MAGENTA, padx=28, pady=20)
    loading_box.pack(pady=60)
    loading = tk.Label(loading_box, text="", bg=PANEL, fg=MAGENTA,
                       font=("Courier New", 18, "bold"))
    loading.pack()

    blink_state = {"on": True}

    def blink():
        if not loading.winfo_exists():
            return
        blink_state["on"] = not blink_state["on"]
        loading.config(
            text="ГЕНЕРАЦИЯ ПРОСТЫХ ЧИСЕЛ" + ("█" if blink_state["on"] else " "),
            fg=MAGENTA if blink_state["on"] else CYAN)
        root.after(450, blink)

    blink()

    # ----- Фоновые вычисления -----
    result_queue = queue.Queue()

    def run_crypto():
        try:
            rsa = RSA(bits=bits, e=e)
            cipher = rsa.encrypt(name)
            restored = rsa.decrypt(cipher, len(name))
            ok = restored == name.upper()
            n = rsa.pub["n"]
            params = get_private_params(rsa)
            steps = build_steps(cipher, params["d"], n, len(name))
            result_queue.put(("ok", (rsa, cipher, restored, ok, n, steps, params)))
        except Exception as exc:
            import traceback
            traceback.print_exc()
            result_queue.put(("error", str(exc)))

    def poll_queue():
        try:
            kind, data = result_queue.get_nowait()
        except queue.Empty:
            root.after(100, poll_queue)
            return

        loading_box.destroy()
        if kind == "ok":
            rsa, cipher, restored, ok, n, steps, params = data
            build_results(content, rsa, cipher, restored, ok, n, name,
                          root, steps, params)
        else:
            body = neon_panel(content, "Ошибка", RED)
            tk.Label(body, text=data, bg=PANEL, fg=RED,
                     font=FONT_BLOCK, wraplength=WRAP,
                     justify="left").pack(anchor="w")

        canvas.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

    threading.Thread(target=run_crypto, daemon=True).start()
    root.after(100, poll_queue)
    root.mainloop()


if __name__ == "__main__":
    show_window("Тарасов Максим Валерьевич", bits=512, e=65537)