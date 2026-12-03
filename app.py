import os
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

APP_VERSION = "0.1.7"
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
        tk.Button(root, text="–", command=root.iconify, relief="flat",
                  bg="#e5e7eb", fg="#25283a", font=("Segoe UI", 15, "bold"),
                  width=3, pady=1, cursor="hand2").place(relx=1.0, x=-24, y=18, anchor="ne")
        tk.Button(root, text="Restablecer", command=self.reset_form, relief="flat",
                  bg="#eceef7", fg="#353b76", padx=12, pady=6,
                  cursor="hand2").place(relx=1.0, x=-72, y=20, anchor="ne")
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

        tk.Label(right, text="4 · ¿Qué cambio quieres?", bg=CARD, fg="#25283a",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(18, 6))
        self.instruction_placeholder = "Sin referencia: describe el cambio. Ej. cambia el color a rojo, conviértelo en madera…"
        self.instruction = tk.Text(right, height=5, wrap="word", font=("Segoe UI", 10),
                                   relief="solid", bd=1)
        self.instruction.pack(fill="x", padx=16)
        self.instruction.insert("1.0", self.instruction_placeholder)
        self.instruction.config(fg="#9a9daa")
        self.instruction.bind("<FocusIn>", self.clear_instruction_placeholder)
        self.instruction.bind("<FocusOut>", self.restore_instruction_placeholder)

        self.selection_label = tk.Label(right, text="Zona: todavía no seleccionada", bg=CARD,
                                        fg="#777b89", font=("Segoe UI", 9), wraplength=290)
        self.selection_label.pack(anchor="w", padx=16, pady=(12, 4))
        tk.Button(right, text="Borrar selección", command=self.clear_selection,
                  relief="flat", bg=CARD, fg="#777b89").pack(anchor="w", padx=16)
        tk.Button(right, text="Generar", command=self.generate_package,
                  relief="flat", bg=ACCENT, fg="white", font=("Segoe UI", 10, "bold"),
                  padx=12, pady=10).pack(fill="x", padx=16, pady=(18, 8))
        tk.Button(right, text="Guardar solo el prompt…", command=self.save_prompt,
                  relief="flat", bg="#eceef7", fg="#353b76", padx=12, pady=8).pack(fill="x", padx=16)
        tk.Label(right, text="Generar prepara y copia las fotos y el prompt para pegarlos en la IA.",
                 bg=CARD, fg="#9a9daa", font=("Segoe UI", 8), wraplength=290,
                 justify="left").pack(anchor="w", padx=16, pady=(16, 12))

    def reset_form(self):
        """Limpia la sesión actual sin borrar archivos ni la carpeta Modelos."""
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

        self.canvas.delete("all")
        self.selection_label.config(text="Zona: todavía no seleccionada")
        self.object_entry.delete(0, "end")
        self.object_entry.insert(0, "Ej. coche, lámpara, perro…")
        self.instruction.delete("1.0", "end")
        self.instruction.insert("1.0", self.instruction_placeholder)
        self.instruction.config(fg="#9a9daa")
        self.ref_preview.config(image="", text="Sin foto de referencia", height=7)
        self.root.update_idletasks()

    def clear_placeholder(self, _event=None):
        if self.object_entry.get().startswith("Ej."):
            self.object_entry.delete(0, "end")

    def clear_instruction_placeholder(self, _event=None):
        if self.instruction.get("1.0", "end").strip() == self.instruction_placeholder:
            self.instruction.delete("1.0", "end")
            self.instruction.config(fg="#25283a")

    def restore_instruction_placeholder(self, _event=None):
        if not self.instruction.get("1.0", "end").strip():
            self.instruction.insert("1.0", self.instruction_placeholder)
            self.instruction.config(fg="#9a9daa")

    def get_instruction(self):
        value = self.instruction.get("1.0", "end").strip()
        return "" if value == self.instruction_placeholder else value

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
            object_name = "objeto o elemento señalado en la zona seleccionada"
        instruction = self.get_instruction()

        if self.reference_path:
            change_text = instruction or (
                "Sustituye el objeto seleccionado por el objeto de la foto de referencia. "
                "Adapta su tamaño, posición y orientación a la fotografía original."
            )
        else:
            change_text = instruction or "Describe el cambio solicitado para el objeto seleccionado."

        lines = [
            "INSTRUCCIÓN DIRECTA: EDITA LA FOTOGRAFÍA BASE Y DEVUELVE LA IMAGEN FINAL.",
            "No redactes otro prompt, no expliques los pasos y no respondas solo con texto. Realiza la edición solicitada.",
            "",
            "OBJETO QUE DEBE MODIFICARSE",
            object_name,
            "",
            "CAMBIO QUE DEBES REALIZAR",
            change_text,
            "",
            "REGLAS DE EDICIÓN",
            "1. 01_foto_original.jpg es la fotografía BASE. Edita esa imagen, no la referencia.",
            "2. La zona indicada en 02_original_zona_marcada.jpg señala qué objeto o área debe cambiarse.",
            "3. 03_zona_seleccionada.jpg es un acercamiento que ayuda a identificar los detalles del objeto.",
            "4. Modifica únicamente el objeto o la zona seleccionada. No cambies elementos ajenos a la petición.",
            "5. Conserva el resto de la fotografía: personas, objetos, fondo, encuadre, perspectiva, iluminación y composición.",
            "6. Integra el resultado de forma realista, respetando escala, perspectiva, sombras, reflejos y luz.",
            "7. No reproduzcas el rectángulo, las marcas ni los bordes de selección en la imagen final.",
        ]
        if self.reference_path:
            lines.append("8. 04_foto_referencia.jpg es una REFERENCIA VISUAL. Úsala para guiar la apariencia del objeto o el cambio solicitado; no la uses como imagen base ni copies elementos ajenos al pedido.")
        else:
            lines.append("8. No hay foto de referencia. Basa la edición exclusivamente en la descripción escrita y en la fotografía original. Si se pide sustituir el objeto, crea el sustituto descrito; si se pide modificarlo, conserva su identidad y cambia solo lo indicado.")
        lines.extend([
            "",
            "RESULTADO",
            "Devuelve una única fotografía editada, completa y natural. No devuelvas un collage, comparación, recorte aislado ni explicación.",
            "Si no puedes acceder a alguno de los archivos adjuntos, dilo claramente y solicita que se adjunte; no finjas haberlo recibido.",
        ])
        return "\n".join(lines)

    def generate_package(self):
        if self.original is None:
            messagebox.showwarning("Falta la fotografía", "Primero abre la fotografía original.")
            return
        if not self.selection:
            messagebox.showwarning("Falta seleccionar la zona", "Marca con el ratón el área que quieres cambiar.")
            return

        if not self.reference_path and not self.get_instruction():
            messagebox.showwarning(
                "Describe el cambio",
                "Como no has añadido una foto de referencia, escribe qué quieres hacerle al objeto."
            )
            self.instruction.focus_set()
            return

        prompt = self.build_prompt()
        x1, y1, x2, y2 = self.selection
        crop = self.original.crop((x1, y1, x2, y2))

        # Igual que Cambiador: crear Modelos junto al EXE (o junto a app.py
        # en modo desarrollo), y cada generación dentro de una carpeta propia.
        import sys
        app_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
        base_dir = app_dir / "Modelos"
        try:
            base_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            package_dir = base_dir / stamp
            counter = 2
            while package_dir.exists():
                package_dir = base_dir / f"{stamp}_{counter}"
                counter += 1
            package_dir.mkdir(parents=True, exist_ok=False)
            original_file = package_dir / "01_foto_original.jpg"
            marked_file = package_dir / "02_original_zona_marcada.jpg"
            crop_file = package_dir / "03_zona_seleccionada.jpg"
            prompt_file = package_dir / "mensaje.txt"

            self.original.save(original_file, "JPEG", quality=96, subsampling=0)
            marked = self.original.copy()
            from PIL import ImageDraw
            draw = ImageDraw.Draw(marked)
            draw.rectangle((x1, y1, x2, y2), outline=(255, 190, 20), width=max(4, min(self.original.size) // 250))
            marked.save(marked_file, "JPEG", quality=96, subsampling=0)
            crop.save(crop_file, "JPEG", quality=96, subsampling=0)
            files = [original_file, marked_file, crop_file]
            if self.reference is not None:
                ref_file = package_dir / "04_foto_referencia.jpg"
                self.reference.save(ref_file, "JPEG", quality=96, subsampling=0)
                files.append(ref_file)

            full_prompt = prompt
            # Guardar el mensaje exactamente como hace Cambiador (UTF-8).
            prompt_file.write_text(full_prompt, encoding="utf-8")
            if not prompt_file.is_file() or prompt_file.stat().st_size == 0:
                raise OSError("No se creó mensaje.txt o quedó vacío.")
        except Exception as exc:
            messagebox.showerror("No se pudo preparar el paquete", f"No se han podido guardar las imágenes y el prompt.\n\n{exc}")
            return

        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(full_prompt)
            self.root.update()
            if os.name == "nt":
                import ctypes
                from ctypes import wintypes

                file_data = ("\0".join(str(p.resolve()) for p in [*files, prompt_file]) + "\0\0").encode("utf-16le")

                class DROPFILES(ctypes.Structure):
                    _fields_ = [("pFiles", wintypes.DWORD), ("pt_x", wintypes.LONG), ("pt_y", wintypes.LONG),
                                ("fNC", wintypes.BOOL), ("fWide", wintypes.BOOL)]

                drop = DROPFILES(ctypes.sizeof(DROPFILES), 0, 0, False, True)
                user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
                kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
                kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
                kernel32.GlobalLock.restype = ctypes.c_void_p
                kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
                kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
                user32.SetClipboardData.restype = wintypes.HANDLE
                user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]

                hdrop = kernel32.GlobalAlloc(0x0002, ctypes.sizeof(drop) + len(file_data))
                ptr = kernel32.GlobalLock(hdrop)
                ctypes.memmove(ptr, ctypes.byref(drop), ctypes.sizeof(drop))
                ctypes.memmove(ptr + ctypes.sizeof(drop), file_data, len(file_data))
                kernel32.GlobalUnlock(hdrop)

                text_data = (full_prompt + "\0").encode("utf-16le")
                htext = kernel32.GlobalAlloc(0x0002, len(text_data))
                tptr = kernel32.GlobalLock(htext)
                ctypes.memmove(tptr, text_data, len(text_data))
                kernel32.GlobalUnlock(htext)

                if not user32.OpenClipboard(None):
                    raise OSError("Windows no ha permitido abrir el portapapeles.")
                try:
                    user32.EmptyClipboard()
                    if not user32.SetClipboardData(15, hdrop):
                        raise OSError("No se pudieron copiar los archivos al portapapeles.")
                    if not user32.SetClipboardData(13, htext):
                        raise OSError("No se pudo copiar el prompt al portapapeles.")
                finally:
                    user32.CloseClipboard()
        except Exception as exc:
            messagebox.showerror("Error al copiar", f"El paquete está guardado en:\n{package_dir}\n\nPero no se pudo copiar todo al portapapeles:\n{exc}")
            return

        messagebox.showinfo(
            "¡Generación preparada!",
            "Se ha copiado el prompt y se han preparado los archivos en el portapapeles.\n\n"
            "Pega (Ctrl+V) en el chat de la IA. Comprueba que las fotos aparecen como adjuntos. "
            "Si el chat solo pega el texto, adjunta las imágenes de esta carpeta y vuelve a pegar el prompt.\n\n"
            f"Paquete guardado en:\n{package_dir}"
        )

    def save_prompt(self, prompt=None):
        if prompt is None and not self.reference_path and not self.get_instruction():
            messagebox.showwarning(
                "Describe el cambio",
                "Como no has añadido una foto de referencia, escribe qué quieres hacerle al objeto."
            )
            self.instruction.focus_set()
            return
        prompt = prompt or self.build_prompt()
        path = filedialog.asksaveasfilename(title="Guardar instrucción",
            defaultextension=".txt", filetypes=[("Archivo de texto", "*.txt")],
            initialfile="instruccion_cambia_cosas.txt")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig", newline="\r\n") as f:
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
