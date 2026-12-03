import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

APP_VERSION = "0.1.0"
BG = "#f3f4f6"
CARD = "#ffffff"
ACCENT = "#5b67d8"

class CambiaCosasApp:
    def __init__(self, root):
        self.root = root
        root.title(f"CambiaCosas · {APP_VERSION}")
        root.geometry("1120x760")
        root.minsize(900, 650)
        root.configure(bg=BG)
        self.original = None
        self.reference = None
        self.original_path = ""
        self.reference_path = ""
        self.tk_original = None
        self.tk_reference = None
        self.scale = 1.0
        self.offset = (0, 0)
        self.start = None
        self.rect = None
        self.selection = None

        tk.Label(root, text="CambiaCosas", font=("Segoe UI", 22, "bold"),
                 bg=BG, fg="#202333").pack(anchor="w", padx=24, pady=(18, 2))
        tk.Label(root, text="Cambia un objeto o una zona. Mantén intacto el resto de la fotografía.",
                 font=("Segoe UI", 10), bg=BG, fg="#626779").pack(anchor="w", padx=26, pady=(0, 14))

        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=20, pady=4)
        left = tk.Frame(body, bg=CARD, highlightbackground="#e1e3e9", highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        right = tk.Frame(body, bg=CARD, width=330, highlightbackground="#e1e3e9", highlightthickness=1)
        right.pack(side="right", fill="y", padx=(10, 0))
        right.pack_propagate(False)

        top = tk.Frame(left, bg=CARD)
        top.pack(fill="x", padx=14, pady=12)
        tk.Label(top, text="1 · Fotografía original", font=("Segoe UI", 12, "bold"),
                 bg=CARD, fg="#25283a").pack(side="left")
        tk.Button(top, text="Abrir foto…", command=self.open_original, relief="flat",
                  bg=ACCENT, fg="white", padx=14, pady=6, cursor="hand2").pack(side="right")
        self.canvas = tk.Canvas(left, bg="#e9ebf0", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        self.canvas.bind("<ButtonPress-1>", self.begin_selection)
        self.canvas.bind("<B1-Motion>", self.drag_selection)
        self.canvas.bind("<ButtonRelease-1>", self.finish_selection)
        tk.Label(left, text="Arrastra el ratón sobre la imagen para marcar la zona que quieres cambiar.",
                 bg=CARD, fg="#777b89", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(0, 12))

        tk.Label(right, text="2 · ¿Qué objeto es?", bg=CARD, fg="#25283a",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(16, 6))
        self.object_entry = tk.Entry(right, font=("Segoe UI", 10), relief="solid", bd=1)
        self.object_entry.pack(fill="x", padx=16, ipady=6)
        self.object_entry.insert(0, "Ej. coche, lámpara, perro…")
        self.object_entry.bind("<FocusIn>", self.clear_placeholder)

        tk.Label(right, text="3 · Foto de referencia (opcional)", bg=CARD, fg="#25283a",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(18, 6))
        self.ref_preview = tk.Label(right, text="Sin foto de referencia", bg="#f0f1f5",
                                    fg="#777b89", height=7)
        self.ref_preview.pack(fill="x", padx=16)
        tk.Button(right, text="Cargar referencia…", command=self.open_reference,
                  relief="flat", bg="#eceef7", fg="#353b76", padx=10, pady=7).pack(fill="x", padx=16, pady=(8, 4))
        tk.Button(right, text="Quitar referencia", command=self.remove_reference,
                  relief="flat", bg=CARD, fg="#777b89").pack(fill="x", padx=16)

        tk.Label(right, text="4 · Instrucción", bg=CARD, fg="#25283a",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(18, 6))
        self.instruction = tk.Text(right, height=5, wrap="word", font=("Segoe UI", 10),
                                   relief="solid", bd=1)
        self.instruction.pack(fill="x", padx=16)
        self.instruction.insert("1.0", "Sustituye el objeto seleccionado por el de referencia, conservando el encuadre y la iluminación.")

        self.selection_label = tk.Label(right, text="Zona: todavía no seleccionada", bg=CARD,
                                        fg="#777b89", font=("Segoe UI", 9), wraplength=290)
        self.selection_label.pack(anchor="w", padx=16, pady=(12, 4))
        tk.Button(right, text="Borrar selección", command=self.clear_selection,
                  relief="flat", bg=CARD, fg="#777b89").pack(anchor="w", padx=16)
        tk.Button(right, text="Preparar instrucción", command=self.prepare_prompt,
                  relief="flat", bg=ACCENT, fg="white", font=("Segoe UI", 10, "bold"),
                  padx=12, pady=10).pack(fill="x", padx=16, pady=(18, 8))
        tk.Button(right, text="Guardar instrucción…", command=self.save_prompt,
                  relief="flat", bg="#eceef7", fg="#353b76", padx=12, pady=8).pack(fill="x", padx=16)
        tk.Label(right, text="Prototipo inicial · Generación de imagen aún no conectada",
                 bg=CARD, fg="#9a9daa", font=("Segoe UI", 8), wraplength=290,
                 justify="left").pack(anchor="w", padx=16, pady=(16, 12))

    def clear_placeholder(self, _event=None):
        if self.object_entry.get().startswith("Ej."):
            self.object_entry.delete(0, "end")

    def open_original(self):
        path = filedialog.askopenfilename(title="Seleccionar fotografía original",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp *.bmp"), ("Todos", "*.*")])
        if not path:
            return
        try:
            self.original = Image.open(path).convert("RGB")
            self.original_path = path
            self.selection = None
            self.selection_label.config(text="Zona: todavía no seleccionada")
            self.draw_original()
        except Exception as exc:
            messagebox.showerror("No se pudo abrir la imagen", str(exc))

    def draw_original(self):
        if self.original is None:
            return
        self.root.update_idletasks()
        w = max(self.canvas.winfo_width(), 100)
        h = max(self.canvas.winfo_height(), 100)
        iw, ih = self.original.size
        self.scale = min(w / iw, h / ih)
        nw, nh = int(iw * self.scale), int(ih * self.scale)
        self.offset = ((w - nw) // 2, (h - nh) // 2)
        shown = self.original.resize((nw, nh), Image.Resampling.LANCZOS)
        self.tk_original = ImageTk.PhotoImage(shown)
        self.canvas.delete("all")
        self.canvas.create_image(self.offset[0], self.offset[1], image=self.tk_original, anchor="nw")
        if self.selection:
            x1, y1, x2, y2 = self.selection
            ox, oy = self.offset
            self.rect = self.canvas.create_rectangle(ox+x1*self.scale, oy+y1*self.scale,
                ox+x2*self.scale, oy+y2*self.scale, outline="#ffcc43", width=3, dash=(5, 3))

    def canvas_to_image(self, x, y):
        ox, oy = self.offset
        ix = (x - ox) / self.scale
        iy = (y - oy) / self.scale
        return max(0, min(self.original.width, int(ix))), max(0, min(self.original.height, int(iy)))

    def begin_selection(self, event):
        if self.original is None:
            return
        self.start = self.canvas_to_image(event.x, event.y)
        if self.rect:
            self.canvas.delete(self.rect)
        self.rect = self.canvas.create_rectangle(event.x, event.y, event.x, event.y,
                                                outline="#ffcc43", width=3, dash=(5, 3))

    def drag_selection(self, event):
        if self.start and self.rect:
            ox, oy = self.offset
            x1, y1 = self.start
            self.canvas.coords(self.rect, ox+x1*self.scale, oy+y1*self.scale, event.x, event.y)

    def finish_selection(self, event):
        if not self.start or self.original is None:
            return
        end = self.canvas_to_image(event.x, event.y)
        x1, x2 = sorted((self.start[0], end[0]))
        y1, y2 = sorted((self.start[1], end[1]))
        if x2-x1 >= 4 and y2-y1 >= 4:
            self.selection = (x1, y1, x2, y2)
            self.selection_label.config(text=f"Zona seleccionada: {x2-x1} × {y2-y1} px")
        else:
            self.selection = None
            self.selection_label.config(text="Zona: selección demasiado pequeña")
        self.start = None
        self.draw_original()

    def clear_selection(self):
        self.selection = None
        self.selection_label.config(text="Zona: todavía no seleccionada")
        self.draw_original()

    def open_reference(self):
        path = filedialog.askopenfilename(title="Seleccionar foto de referencia",
            filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.webp *.bmp"), ("Todos", "*.*")])
        if not path:
            return
        try:
            self.reference = Image.open(path).convert("RGB")
            self.reference_path = path
            thumb = self.reference.copy()
            thumb.thumbnail((260, 150))
            self.tk_reference = ImageTk.PhotoImage(thumb)
            self.ref_preview.config(image=self.tk_reference, text="", height=0)
        except Exception as exc:
            messagebox.showerror("No se pudo abrir la referencia", str(exc))

    def remove_reference(self):
        self.reference = None
        self.reference_path = ""
        self.tk_reference = None
        self.ref_preview.config(image="", text="Sin foto de referencia", height=7)

    def build_prompt(self):
        object_name = self.object_entry.get().strip()
        if not object_name or object_name.startswith("Ej."):
            object_name = "objeto indicado en la zona seleccionada"
        instruction = self.instruction.get("1.0", "end").strip()
        lines = [
            "EDITAR LA FOTOGRAFÍA ORIGINAL.",
            f"Objeto o elemento seleccionado: {object_name}.",
            "Modificar únicamente la zona marcada en la imagen original.",
            "Mantener sin cambios el resto de la fotografía: composición, perspectiva, fondo, personas u objetos ajenos a la selección.",
        ]
        if self.reference_path:
            lines.append("Usar la fotografía de referencia cargada para guiar la apariencia del objeto sustituido; respetar sus características visibles.")
        else:
            lines.append("No hay foto de referencia; seguir la descripción escrita por el usuario.")
        if instruction:
            lines.append("Instrucción adicional: " + instruction)
        if self.selection:
            lines.append(f"Rectángulo de selección en píxeles de la imagen original: {self.selection}.")
        return "\n".join(lines)

    def prepare_prompt(self):
        if self.original is None:
            messagebox.showwarning("Falta la fotografía", "Primero abre la fotografía original.")
            return
        if not self.selection:
            messagebox.showwarning("Falta seleccionar la zona", "Marca con el ratón el área que quieres cambiar.")
            return
        prompt = self.build_prompt()
        win = tk.Toplevel(self.root)
        win.title("Instrucción preparada")
        win.geometry("620x420")
        txt = tk.Text(win, wrap="word", font=("Segoe UI", 10))
        txt.pack(fill="both", expand=True, padx=12, pady=12)
        txt.insert("1.0", prompt)
        txt.configure(state="disabled")
        tk.Button(win, text="Guardar como TXT…", command=lambda: self.save_prompt(prompt),
                  bg=ACCENT, fg="white", relief="flat", padx=12, pady=8).pack(pady=(0, 12))

    def save_prompt(self, prompt=None):
        prompt = prompt or self.build_prompt()
        path = filedialog.asksaveasfilename(title="Guardar instrucción",
            defaultextension=".txt", filetypes=[("Archivo de texto", "*.txt")],
            initialfile="instruccion_cambia_cosas.txt")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(prompt)
                f.write("\n\nFoto original: " + (self.original_path or "no cargada"))
                f.write("\nFoto de referencia: " + (self.reference_path or "no cargada"))
            messagebox.showinfo("Guardado", "La instrucción se ha guardado.")
        except Exception as exc:
            messagebox.showerror("Error al guardar", str(exc))

if __name__ == "__main__":
    root = tk.Tk()
    app = CambiaCosasApp(root)
    root.mainloop()
