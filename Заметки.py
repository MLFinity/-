import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import json, os, webbrowser

notes = {}
blocks = []

def load_data():
    global notes
    try:
        with open("notes_data.json", "r", encoding="utf-8") as f:
            notes = json.load(f)
    except:
        notes = {}

def save_data():
    with open("notes_data.json", "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=2)

def refresh_note_list():
    note_menu['menu'].delete(0, 'end')
    for key in sorted(notes.keys()):
        note_menu['menu'].add_command(label=key, command=lambda k=key: select_note(k))
    note_var.set("Выбрать заметку")

def select_note(key):
    title_entry.delete(0, tk.END)
    title_entry.insert(0, notes[key].get("title", ""))
    day_spin.delete(0, tk.END)
    day_spin.insert(0, notes[key].get("day", ""))
    month_var.set(notes[key].get("month", ""))
    year_spin.delete(0, tk.END)
    year_spin.insert(0, notes[key].get("year", ""))
    weekday_var.set(notes[key].get("weekday", ""))
    clear_blocks()
    for block in notes[key].get("blocks", []):
        if block["type"] == "text":
            add_text_block(block.get("text", ""), block.get("crossed", False))
        elif block["type"] == "image":
            add_image_block(block.get("path", ""))
        elif block["type"] == "video":
            add_video_block(block.get("link", ""))
        elif block["type"] == "file":
            add_file_block(block.get("path", ""))

def clear_blocks():
    for frame in blocks:
        frame.destroy()
    blocks.clear()

def make_draggable(widget):
    def start_drag(event):
        widget._drag_start_y = event.y_root
    def drag(event):
        dy = event.y_root - widget._drag_start_y
        widget.place_configure(y=widget.winfo_y() + dy)
        widget._drag_start_y = event.y_root
    def release(event):
        widget.place_forget()
        widget.pack(pady=5, anchor="w")
    widget.bind("<Button-1>", start_drag)
    widget.bind("<B1-Motion>", drag)
    widget.bind("<ButtonRelease-1>", release)

def add_text_block(text="", crossed=False):
    frame = tk.Frame(blocks_frame, bg="#ffffff", relief="raised", bd=2)
    entry = tk.Text(frame, height=3, font=("Arial", 12), wrap="word", width=60)
    entry.insert("1.0", text)
    if crossed:
        entry.tag_configure("cross", overstrike=1)
        entry.tag_add("cross", "1.0", tk.END)
    def toggle_cross():
        if "cross" in entry.tag_names("1.0"):
            entry.tag_remove("cross", "1.0", tk.END)
        else:
            entry.tag_configure("cross", overstrike=1)
            entry.tag_add("cross", "1.0", tk.END)
    btn = tk.Button(frame, text="✅", command=toggle_cross)
    entry.pack(side="left", padx=5, pady=5)
    btn.pack(side="right", padx=5)
    frame.pack(pady=5, anchor="w")
    make_draggable(frame)
    blocks.append(frame)

def add_image_block(path=""):
    frame = tk.Frame(blocks_frame, bg="#ffffff", relief="raised", bd=2)
    label = tk.Label(frame, bg="#ffffff")
    label.pack(padx=5, pady=5)
    try:
        img = Image.open(path)
        img.thumbnail((400, 300))
        photo = ImageTk.PhotoImage(img)
        label.config(image=photo)
        label.image = photo
        frame.image_path = path
    except:
        label.config(text="Ошибка загрузки изображения")
    frame.pack(pady=5, anchor="w")
    make_draggable(frame)
    blocks.append(frame)

def add_video_block(link=""):
    frame = tk.Frame(blocks_frame, bg="#ffffff", relief="raised", bd=2)
    name = link.split("/")[-1][:30]
    label = tk.Label(frame, text=f"🎥 {name}", font=("Arial", 12), fg="blue", bg="#ffffff", cursor="hand2")
    label.pack(padx=5, pady=5)
    label.bind("<Button-1>", lambda e: webbrowser.open(link))
    frame.link = link
    frame.pack(pady=5, anchor="w")
    make_draggable(frame)
    blocks.append(frame)

def add_file_block(path=""):
    frame = tk.Frame(blocks_frame, bg="#ffffff", relief="raised", bd=2)
    name = os.path.basename(path)
    label = tk.Label(frame, text=f"📄 {name}", font=("Arial", 12), fg="black", bg="#ffffff", cursor="hand2")
    label.pack(padx=5, pady=5)
    label.bind("<Button-1>", lambda e: os.startfile(path))
    frame.file_path = path
    frame.pack(pady=5, anchor="w")
    make_draggable(frame)
    blocks.append(frame)

def choose_image_block():
    path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.bmp")])
    if path:
        add_image_block(path)

def choose_file_block():
    path = filedialog.askopenfilename()
    if path:
        add_file_block(path)

def add_video_block_dialog():
    popup = tk.Toplevel(root)
    popup.title("Добавить видео")
    popup.geometry("300x100")
    tk.Label(popup, text="Ссылка на видео:", font=("Arial", 12)).pack(pady=5)
    entry = tk.Entry(popup, font=("Arial", 12))
    entry.pack(pady=5)
    def confirm():
        link = entry.get().strip()
        if link:
            add_video_block(link)
        popup.destroy()
    tk.Button(popup, text="Добавить", command=confirm).pack(pady=5)

def save_note():
    title = title_entry.get().strip()
    day = day_spin.get().strip()
    month = month_var.get().strip()
    year = year_spin.get().strip()
    weekday = weekday_var.get().strip()
    if not title:
        messagebox.showerror("Ошибка", "Введите название заметки")
        return
    date_part = f"{weekday} {day}.{month}.{year}" if day and month and year and weekday else ""
    key = f"{title} — {date_part}" if date_part else title
    if key in notes:
        if not messagebox.askyesno("Повтор", f"Заметка '{key}' уже есть. Заменить?"):
            return
    block_data = []
    for frame in blocks:
        children = frame.winfo_children()
        if isinstance(children[0], tk.Text):
            text = children[0].get("1.0", tk.END).strip()
            crossed = "cross" in children[0].tag_names("1.0")
            block_data.append({"type": "text", "text": text, "crossed": crossed})
        elif hasattr(frame, "image_path"):
            block_data.append({"type": "image", "path": frame.image_path})
        elif hasattr(frame, "link"):
            block_data.append({"type": "video", "link": frame.link})
        elif hasattr(frame, "file_path"):
            block_data.append({"type": "file", "path": frame.file_path})
    notes[key] = {
        "title": title,
        "day": day,
        "month": month,
        "year": year,
        "weekday": weekday,
        "blocks": block_data
    }
    save_data()
    refresh_note_list()
    messagebox.showinfo("Сохранено", f"Заметка '{key}' сохранена")

load_data()

root = tk.Tk()
root.title("Заметочник")
root.geometry("1100x850")
root.configure(bg="#f0f0f0")

top_frame = tk.Frame(root, bg="#f0f0f0")
top_frame.pack(pady=10)

tk.Label(top_frame, text="Название:", font=("Arial", 12)).grid(row=0, column=0)
title_entry = tk.Entry(top_frame, width=30)
title_entry.grid(row=0, column=1)

tk.Label(top_frame, text="День:", font=("Arial", 12)).grid(row=0, column=2)
day_spin = tk.Spinbox(top_frame, from_=1, to=31, width=4)
day_spin.grid(row=0, column=3)

tk.Label(top_frame, text="Месяц:", font=("Arial", 12)).grid(row=0, column=4)
month_var = tk.StringVar()
month_menu = tk.OptionMenu(top_frame, month_var, "янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек")
month_menu.config(width=5)
month_menu.grid(row=0, column=5)

tk.Label(top_frame, text="Год:", font=("Arial", 12)).grid(row=0, column=6)
year_spin = tk.Spinbox(top_frame, from_=2025, to=2100, width=6)
year_spin.grid(row=0, column=7)

tk.Label(top_frame, text="День недели:", font=("Arial", 12)).grid(row=0, column=8)
weekday_var = tk.StringVar()
weekday_menu = tk.OptionMenu(top_frame, weekday_var, "ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС")
weekday_menu.config(width=4)
weekday_menu.grid(row=0, column=9)

tk.Button(top_frame, text="💾 Сохранить", command=save_note).grid(row=0, column=10, padx=10)

note_var = tk.StringVar()
note_var.set("Выбрать заметку")
note_menu = tk.OptionMenu(top_frame, note_var, "")
note_menu.grid(row=0, column=11)
refresh_note_list()

canvas = tk.Canvas(root, bg="#ffffff")
scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)
canvas.configure(yscrollcommand=scrollbar.set)

blocks_frame = tk.Frame(canvas, bg="#ffffff")
canvas.create_window((0, 0), window=blocks_frame, anchor="nw")

def on_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))

blocks_frame.bind("<Configure>", on_configure)

bottom_frame = tk.Frame(root, bg="#f0f0f0")
bottom_frame.pack(pady=10)

tk.Button(bottom_frame, text="➕ Текст", command=lambda: add_text_block()).pack(side="left", padx=5)
tk.Button(bottom_frame, text="🖼 Фото", command=choose_image_block).pack(side="left", padx=5)
tk.Button(bottom_frame, text="🎥 Видео", command=add_video_block_dialog).pack(side="left", padx=5)
tk.Button(bottom_frame, text="📄 Файл", command=choose_file_block).pack(side="left", padx=5)

root.mainloop()
