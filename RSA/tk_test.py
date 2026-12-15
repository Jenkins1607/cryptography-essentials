import queue
import threading
import tkinter as tk

from RSA.rsa import RSA

# ---------- Палитра: матрица / терминал ----------
BG      = "#0a0e0a"
PANEL   = "#0f1a0f"
BORDER  = "#1f3d1f"
TEXT    = "#7CFF6B"
DIM     = "#3a7a33"
NEON    = "#39FF14"
CYAN    = "#00F0FF"
AMBER   = "#FFB000"
ALERT   = "#FF3860"

FONT_MONO      = ("Menlo", 12)
FONT_MONO_BIG  = ("Menlo", 18, "bold")
FONT_MONO_SM   = ("Menlo", 10)
FONT_HEAD      = ("Menlo", 26, "bold")

WRAP = 820
TYPE_DELAY = 12  # мс между символами при «печати»


def make_panel(parent, title, color=NEON):
    """Панель в стиле терминала: рамка + заголовок в квадратных скобках."""
    frame = tk.Frame(parent, bg=PANEL, highlightthickness=1,
                     highlightbackground=BORDER, padx=18, pady=12)
    frame.pack(fill="x", pady=8)
    tk.Label(frame, text=f"[ {title.upper()} ]", bg=PANEL, fg=color,
             font=FONT_MONO_SM).pack(anchor="w")
    return frame


def make_block(parent, text, color=TEXT, font=FONT_MONO, animate=False, root=None):
    """Текстовый блок. При animate=True текст печатается посимвольно."""
    label = tk.Label(parent, text="" if animate else text, bg="#050805",
                     fg=color, font=font, justify="left", anchor="w",
                     wraplength=WRAP, padx=12, pady=10)
    label.pack(fill="x", pady=(10, 0))

    if animate and root is not None:
        def type_char(i=0):
            if i <= len(text):
                label.config(text=text[:i] + ("▌" if i < len(text) else ""))
                root.after(TYPE_DELAY, type_char, i + 1)
        type_char()
    return label


def make_stat(parent, label, value, color):
    cell = tk.Frame(parent, bg=PANEL, highlightthickness=1,
                    highlightbackground=BORDER, padx=16, pady=10)
    cell.pack(side="left", fill="x", expand=True, padx=6)
    tk.Label(cell, text=f"> {label}", bg=PANEL, fg=DIM,
             font=FONT_MONO_SM).pack(anchor="w")
    tk.Label(cell, text=value, bg=PANEL, fg=color,
             font=FONT_MONO_BIG).pack(anchor="w")


def build_results(content, rsa, cipher, restored, ok, n, name, root):
    # ----- Статистика -----
    stats = tk.Frame(content, bg=BG)
    stats.pack(fill="x", pady=(0, 4))
    make_stat(stats, "BITS(n)", str(n.bit_length()), CYAN)
    make_stat(stats, "BLOCKS", str(len(cipher)), AMBER)
    make_stat(stats, "STATUS", "PASS" if ok else "FAIL",
              NEON if ok else ALERT)

    # ----- Исходное ФИО -----
    panel = make_panel(content, "input // ФИО")
    make_block(panel, name, color=TEXT, font=FONT_MONO_BIG,
               animate=True, root=root)

    # ----- Открытый ключ -----
    panel = make_panel(content, "public key", color=CYAN)
    tk.Label(panel, text=f"e = {rsa.pub['e']}", bg=PANEL, fg=CYAN,
             font=FONT_MONO).pack(anchor="w", pady=(8, 0))
    tk.Label(panel, text="n =", bg=PANEL, fg=DIM,
             font=FONT_MONO_SM).pack(anchor="w", pady=(10, 0))
    make_block(panel, str(n), color=CYAN)

    # ----- Шифртекст -----
    panel = make_panel(content, "ciphertext // blocks", color=AMBER)
    cipher_text = "\n".join(f"{i + 1:>3} | {c}" for i, c in enumerate(cipher))
    make_block(panel, cipher_text, color=AMBER)

    # ----- Расшифровка -----
    color = NEON if ok else ALERT
    panel = make_panel(content, "decrypted", color=color)
    make_block(panel, restored, color=color, font=FONT_MONO_BIG,
               animate=True, root=root)
    msg = ("> ACCESS GRANTED: расшифровка совпадает с исходным текстом"
           if ok else
           "> ACCESS DENIED: расшифровка НЕ совпадает с исходным текстом")
    tk.Label(panel, text=msg, bg=PANEL, fg=color,
             font=FONT_MONO_SM).pack(anchor="w", pady=(8, 0))


def show_window(name: str, bits: int = 2048, e: int = 65537):
    root = tk.Tk()
    root.title("RSA // DECRYPTOR")
    root.geometry("960x760")
    root.configure(bg=BG)
    root.minsize(760, 500)

    # ----- Шапка -----
    header = tk.Frame(root, bg=BG, padx=30, pady=18)
    header.pack(fill="x")
    tk.Label(header, text="RSA//CRYPT", bg=BG, fg=NEON,
             font=FONT_HEAD).pack(anchor="w")
    tk.Label(header, text=f"> session started :: key_size={bits}b :: e={e}",
             bg=BG, fg=DIM, font=FONT_MONO_SM).pack(anchor="w")
    tk.Frame(header, bg=BORDER, height=1).pack(fill="x", pady=(10, 0))

    # ----- Canvas + Scrollbar -----
    outer = tk.Frame(root, bg=BG)
    outer.pack(fill="both", expand=True)

    canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
    scrollbar = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    content = tk.Frame(canvas, bg=BG, padx=30)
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
            steps = -ev.delta if abs(ev.delta) < 10 else -int(ev.delta / 120)
            if steps == 0:
                steps = -1 if ev.delta > 0 else 1
            canvas.yview_scroll(steps, "units")

    root.bind_all("<MouseWheel>", on_wheel)
    root.bind_all("<Button-4>", on_wheel)
    root.bind_all("<Button-5>", on_wheel)

    # ----- Индикатор загрузки с мигающим курсором -----
    loading = tk.Label(content, text="> generating safe primes_", bg=BG,
                       fg=NEON, font=("Menlo", 14))
    loading.pack(pady=40)

    blink_state = {"on": True}

    def blink():
        if not loading.winfo_exists():
            return
        blink_state["on"] = not blink_state["on"]
        loading.config(text="> generating safe primes" + ("_" if blink_state["on"] else " "))
        root.after(400, blink)

    blink()

    # ----- Фоновые вычисления -----
    result_queue = queue.Queue()

    def run_crypto():
        try:
            rsa = RSA(bits=bits, e=e)
            cipher = rsa.encrypt(name)
            restored = rsa.decrypt(cipher, len(name))
            ok = restored == name.upper()
            result_queue.put(("ok", (rsa, cipher, restored, ok, rsa.pub["n"])))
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

        loading.destroy()
        if kind == "ok":
            rsa, cipher, restored, ok, n = data
            build_results(content, rsa, cipher, restored, ok, n, name, root)
        else:
            tk.Label(content, text=f"[!] ERROR: {data}", bg=BG, fg=ALERT,
                     font=FONT_MONO).pack(pady=20)

        canvas.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

    threading.Thread(target=run_crypto, daemon=True).start()
    root.after(100, poll_queue)
    root.mainloop()


if __name__ == "__main__":
    show_window("Тарасов Максим Валерьевич", bits=2048, e=65537)