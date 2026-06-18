"""
PDF Organizer & Merger
Aplicación desktop para organizar y unir archivos PDF
Framework: CustomTkinter
Dependencias: pip install customtkinter pypdf Pillow
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter as tk
from pypdf import PdfReader, PdfWriter
from pathlib import Path
import threading
import os
import time
import subprocess
import sys
import webbrowser

# ─── INFO DEL DESARROLLADOR ─────────────────────────────────────────────────
DEV_NAME    = "Cristian"           # ← tu nombre aquí
DEV_CONTACT = "+51 999 999 999"    # ← tu número aquí
DEV_EMAIL   = "contacto@correo.com"
DEV_WEB     = ""                   # URL opcional (o dejar vacío)
APP_VERSION = "1.0.0"

# ─── Tema ────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

ACCENT       = "#3B82F6"
ACCENT_HOVER = "#2563EB"
SUCCESS      = "#22C55E"
WARNING      = "#F59E0B"
DANGER       = "#EF4444"
BG_CARD      = "#1E1E2E"
BG_ITEM      = "#2A2A3E"
BG_FOOTER    = "#161622"
TEXT_MUTED   = "#6B7280"
TEXT_DIM     = "#404060"


# ─── Ventana "Acerca de" ─────────────────────────────────────────────────────
class AboutWindow(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Acerca de")
        self.geometry("400x320")
        self.resizable(False, False)
        self.configure(fg_color="#13131F")
        self.grab_set()           # modal
        self.lift()

        # Icono grande
        ctk.CTkLabel(self, text="📄", font=ctk.CTkFont(size=56)).pack(pady=(28, 4))

        ctk.CTkLabel(
            self, text="PDF Organizer & Merger",
            font=ctk.CTkFont("Segoe UI", 17, "bold"), text_color="white"
        ).pack()

        ctk.CTkLabel(
            self, text=f"Versión {APP_VERSION}",
            font=ctk.CTkFont(size=11), text_color=TEXT_MUTED
        ).pack(pady=(2, 16))

        # Separador
        ctk.CTkFrame(self, height=1, fg_color="#2A2A3E").pack(fill="x", padx=32)

        # Info del dev
        dev_frame = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=12)
        dev_frame.pack(fill="x", padx=28, pady=16, ipady=10)

        ctk.CTkLabel(
            dev_frame, text="DESARROLLADO POR",
            font=ctk.CTkFont(size=9, weight="bold"), text_color=TEXT_MUTED
        ).pack(pady=(8, 2))

        ctk.CTkLabel(
            dev_frame, text=DEV_NAME,
            font=ctk.CTkFont("Segoe UI", 15, "bold"), text_color="white"
        ).pack()

        ctk.CTkLabel(
            dev_frame, text=f"📞  {DEV_CONTACT}",
            font=ctk.CTkFont(size=12), text_color=ACCENT
        ).pack(pady=2)

        ctk.CTkLabel(
            dev_frame, text=f"✉️  {DEV_EMAIL}",
            font=ctk.CTkFont(size=12), text_color=TEXT_MUTED
        ).pack(pady=(0, 8))

        if DEV_WEB:
            ctk.CTkButton(
                dev_frame, text=f"🌐  {DEV_WEB}",
                command=lambda: webbrowser.open(DEV_WEB),
                fg_color="transparent", hover_color="#2A2A3E",
                font=ctk.CTkFont(size=11), text_color=ACCENT,
                height=26
            ).pack(pady=(0, 4))

        ctk.CTkButton(
            self, text="Cerrar",
            command=self.destroy,
            width=120, height=36,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            corner_radius=10, font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=(0, 20))


# ─── Widget: tarjeta de un PDF ───────────────────────────────────────────────
class PDFCard(ctk.CTkFrame):
    def __init__(self, master, pdf_path: str, index: int,
                 on_remove, on_move_up, on_move_down, **kwargs):
        super().__init__(master, fg_color=BG_ITEM, corner_radius=10, **kwargs)
        self.pdf_path     = pdf_path
        self.index        = index
        self.on_remove    = on_remove
        self.on_move_up   = on_move_up
        self.on_move_down = on_move_down
        self._build()

    def _build(self):
        self.num_label = ctk.CTkLabel(
            self, text=f"{self.index + 1:02d}",
            font=ctk.CTkFont("Consolas", 18, "bold"),
            text_color=ACCENT, width=40
        )
        self.num_label.pack(side="left", padx=(12, 6))

        ctk.CTkLabel(self, text="📄", font=ctk.CTkFont(size=22)).pack(side="left", padx=(0, 8))

        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True)

        name = Path(self.pdf_path).name
        ctk.CTkLabel(
            info_frame, text=name,
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w", text_color="white"
        ).pack(fill="x")

        try:
            reader = PdfReader(self.pdf_path)
            pages  = len(reader.pages)
            size   = os.path.getsize(self.pdf_path) / 1024
            meta   = f"{pages} pág. • {size:.1f} KB • {Path(self.pdf_path).parent.name}"
        except Exception:
            meta = Path(self.pdf_path).parent.name

        ctk.CTkLabel(
            info_frame, text=meta,
            font=ctk.CTkFont(size=11),
            text_color=TEXT_MUTED, anchor="w"
        ).pack(fill="x")

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(side="right", padx=10)

        btn_cfg = dict(width=32, height=32, font=ctk.CTkFont(size=14),
                       fg_color="transparent", hover_color="#3A3A50",
                       corner_radius=8, border_width=0)

        ctk.CTkButton(btn_frame, text="↑", command=self.on_move_up,  **btn_cfg).pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="↓", command=self.on_move_down, **btn_cfg).pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="✕",
                      command=self.on_remove,
                      text_color=DANGER, **btn_cfg).pack(side="left", padx=(2, 0))

    def update_index(self, new_index: int):
        self.index = new_index
        self.num_label.configure(text=f"{new_index + 1:02d}")


# ─── Barra de progreso con estado ───────────────────────────────────────────
class StatusBar(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=BG_CARD, corner_radius=12, **kwargs)

        self.icon  = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=18), width=30)
        self.icon.pack(side="left", padx=(12, 4))

        self.label = ctk.CTkLabel(self, text="Listo para comenzar",
                                  font=ctk.CTkFont(size=12), text_color=TEXT_MUTED,
                                  anchor="w")
        self.label.pack(side="left", fill="x", expand=True)

        self.progress = ctk.CTkProgressBar(self, width=160, height=8)
        self.progress.set(0)
        self.progress.pack(side="right", padx=12)

    def set(self, message: str, color: str = "white", icon: str = "ℹ️", progress: float = 0):
        self.label.configure(text=message, text_color=color)
        self.icon.configure(text=icon)
        self.progress.set(progress)

    def animate_indeterminate(self):
        def _run():
            v = 0.0
            while getattr(self, "_animating", False):
                v = (v + 0.015) % 1.0
                self.progress.set(v)
                time.sleep(0.03)
        self._animating = True
        threading.Thread(target=_run, daemon=True).start()

    def stop_animation(self):
        self._animating = False


# ─── Aplicación principal ────────────────────────────────────────────────────
class PDFOrganizerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PDF Organizer & Merger")
        self.geometry("860x720")
        self.minsize(720, 560)
        self.configure(fg_color="#13131F")
        self.pdf_files: list[str] = []
        self._build_ui()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 0))

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left")

        ctk.CTkLabel(
            title_frame, text="PDF Organizer",
            font=ctk.CTkFont("Segoe UI", 26, "bold"), text_color="white"
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame, text="Arrastra, ordena y combina tus documentos",
            font=ctk.CTkFont(size=12), text_color=TEXT_MUTED
        ).pack(anchor="w")

        header_right = ctk.CTkFrame(header, fg_color="transparent")
        header_right.pack(side="right", anchor="n", pady=2)

        self.badge = ctk.CTkLabel(
            header_right, text="0 archivos",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=ACCENT, corner_radius=20,
            text_color="white", width=80, height=28
        )
        self.badge.pack(anchor="e")

        # Botón "?" de información del dev
        ctk.CTkButton(
            header_right, text="ℹ  Acerca de",
            command=lambda: AboutWindow(self),
            width=100, height=24,
            fg_color="transparent", hover_color="#2A2A3E",
            font=ctk.CTkFont(size=10), text_color=TEXT_MUTED,
            border_width=1, border_color="#2A2A3E", corner_radius=6
        ).pack(anchor="e", pady=(6, 0))

        # ── Toolbar ──────────────────────────────────────────────────────
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=24, pady=14)

        btn_cfg = dict(height=40, corner_radius=10,
                       font=ctk.CTkFont(size=13, weight="bold"))

        ctk.CTkButton(
            toolbar, text="＋  Agregar PDFs",
            command=self.add_files,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            **btn_cfg
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            toolbar, text="🗂  Agregar carpeta",
            command=self.add_folder,
            fg_color="#2D2D42", hover_color="#3A3A55",
            **btn_cfg
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            toolbar, text="⇅  Invertir orden",
            command=self.reverse_order,
            fg_color="#2D2D42", hover_color="#3A3A55",
            **btn_cfg
        ).pack(side="left")

        ctk.CTkButton(
            toolbar, text="🗑  Limpiar todo",
            command=self.clear_all,
            fg_color="#3A1A1A", hover_color="#4A2020",
            text_color=DANGER,
            **btn_cfg
        ).pack(side="right")

        # ── Lista de PDFs ────────────────────────────────────────────────
        list_frame = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=14)
        list_frame.pack(fill="both", expand=True, padx=24, pady=(0, 14))

        self.scroll = ctk.CTkScrollableFrame(
            list_frame, fg_color="transparent",
            scrollbar_button_color="#3A3A50",
            scrollbar_button_hover_color=ACCENT
        )
        self.scroll.pack(fill="both", expand=True, padx=6, pady=6)
        self._show_placeholder()

        # ── Panel inferior ───────────────────────────────────────────────
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=24, pady=(0, 14))

        opts = ctk.CTkFrame(bottom, fg_color=BG_CARD, corner_radius=12)
        opts.pack(side="left", fill="y", padx=(0, 12), ipadx=12, ipady=8)

        ctk.CTkLabel(
            opts, text="OPCIONES",
            font=ctk.CTkFont(size=10, weight="bold"), text_color=TEXT_MUTED
        ).pack(anchor="w", padx=14, pady=(8, 4))

        self.var_compress = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            opts, text="Comprimir resultado",
            variable=self.var_compress,
            font=ctk.CTkFont(size=12),
            fg_color=ACCENT, hover_color=ACCENT_HOVER
        ).pack(anchor="w", padx=14, pady=3)

        self.var_open = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            opts, text="Abrir al finalizar",
            variable=self.var_open,
            font=ctk.CTkFont(size=12),
            fg_color=ACCENT, hover_color=ACCENT_HOVER
        ).pack(anchor="w", padx=14, pady=(3, 8))

        merge_frame = ctk.CTkFrame(bottom, fg_color="transparent")
        merge_frame.pack(side="right", fill="both", expand=True)

        self.merge_btn = ctk.CTkButton(
            merge_frame, text="⬡  UNIR PDFs",
            command=self.merge_pdfs,
            height=72,
            fg_color=SUCCESS, hover_color="#16A34A",
            font=ctk.CTkFont("Segoe UI", 18, "bold"),
            corner_radius=14
        )
        self.merge_btn.pack(fill="both", expand=True)

        # ── Barra de estado ──────────────────────────────────────────────
        self.status = StatusBar(self)
        self.status.pack(fill="x", padx=24, pady=(0, 4))

        # ── Footer de marca personal ─────────────────────────────────────
        footer = ctk.CTkFrame(self, fg_color=BG_FOOTER, corner_radius=0, height=36)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        ctk.CTkLabel(
            footer,
            text=f"⚡  Desarrollado por  {DEV_NAME}   •   {DEV_CONTACT}   •   {DEV_EMAIL}",
            font=ctk.CTkFont(size=10),
            text_color=TEXT_MUTED
        ).pack(side="left", padx=16)

        ctk.CTkLabel(
            footer, text=f"v{APP_VERSION}",
            font=ctk.CTkFont("Consolas", 10),
            text_color=TEXT_DIM
        ).pack(side="right", padx=16)

    # ─── Placeholder ──────────────────────────────────────────────────────
    def _show_placeholder(self):
        ph = ctk.CTkFrame(self.scroll, fg_color="transparent")
        ph.pack(expand=True, pady=60)
        ctk.CTkLabel(ph, text="📂", font=ctk.CTkFont(size=48)).pack()
        ctk.CTkLabel(ph, text="Agrega archivos PDF para comenzar",
                     font=ctk.CTkFont(size=14), text_color=TEXT_MUTED).pack(pady=(8, 4))
        ctk.CTkLabel(ph, text="Usa los botones de arriba o arrastra archivos aquí",
                     font=ctk.CTkFont(size=11), text_color=TEXT_DIM).pack()

    # ─── Archivos ─────────────────────────────────────────────────────────
    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Seleccionar archivos PDF",
            filetypes=[("Archivos PDF", "*.pdf"), ("Todos", "*.*")]
        )
        added = sum(1 for p in paths if p not in self.pdf_files or not self.pdf_files.append(p))
        # limpio duplicados
        seen, clean = set(), []
        for p in paths:
            if p not in seen and p not in self.pdf_files:
                seen.add(p); self.pdf_files.append(p); added += 1
        # recuento real
        added = 0
        for p in paths:
            if p not in self.pdf_files:
                self.pdf_files.append(p); added += 1
        if added:
            self._refresh_list()
            self.status.set(f"{added} archivo(s) agregado(s)", SUCCESS, "✅", 0)

    def add_folder(self):
        folder = filedialog.askdirectory(title="Seleccionar carpeta")
        if not folder:
            return
        paths = sorted(Path(folder).glob("*.pdf"))
        added = 0
        for p in paths:
            sp = str(p)
            if sp not in self.pdf_files:
                self.pdf_files.append(sp); added += 1
        if added:
            self._refresh_list()
            self.status.set(f"{added} PDF(s) importados de la carpeta", SUCCESS, "📁", 0)
        else:
            self.status.set("No se encontraron PDFs nuevos en esa carpeta", WARNING, "⚠️", 0)

    def remove_file(self, path: str):
        self.pdf_files.remove(path)
        self._refresh_list()
        self.status.set("Archivo eliminado de la lista", TEXT_MUTED, "🗑", 0)

    def move_file(self, path: str, direction: int):
        idx = self.pdf_files.index(path)
        new_idx = idx + direction
        if 0 <= new_idx < len(self.pdf_files):
            self.pdf_files[idx], self.pdf_files[new_idx] = \
                self.pdf_files[new_idx], self.pdf_files[idx]
            self._refresh_list()

    def reverse_order(self):
        if self.pdf_files:
            self.pdf_files.reverse()
            self._refresh_list()
            self.status.set("Orden invertido", TEXT_MUTED, "⇅", 0)

    def clear_all(self):
        if self.pdf_files and messagebox.askyesno("Confirmar", "¿Limpiar todos los archivos?"):
            self.pdf_files.clear()
            self._refresh_list()
            self.status.set("Lista limpiada", TEXT_MUTED, "🗑", 0)

    def _refresh_list(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        n = len(self.pdf_files)
        self.badge.configure(text=f"{n} archivo{'s' if n != 1 else ''}")
        if n == 0:
            self._show_placeholder(); return
        for i, path in enumerate(self.pdf_files):
            PDFCard(
                self.scroll, path, i,
                on_remove    = lambda p=path: self.remove_file(p),
                on_move_up   = lambda p=path: self.move_file(p, -1),
                on_move_down = lambda p=path: self.move_file(p, +1),
            ).pack(fill="x", pady=4, padx=4)

    # ─── Merge ────────────────────────────────────────────────────────────
    def merge_pdfs(self):
        if len(self.pdf_files) < 2:
            messagebox.showwarning("Atención", "Agrega al menos 2 archivos PDF para unir.")
            return
        out_path = filedialog.asksaveasfilename(
            title="Guardar PDF unido",
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile="documento_unido.pdf"
        )
        if not out_path:
            return
        self.merge_btn.configure(state="disabled", text="Procesando…")
        self.status.set("Uniendo PDFs…", ACCENT, "⏳", 0)
        self.status.animate_indeterminate()
        threading.Thread(target=self._do_merge, args=(out_path,), daemon=True).start()

    def _do_merge(self, out_path: str):
        try:
            writer = PdfWriter()
            total  = len(self.pdf_files)
            for i, pdf_path in enumerate(self.pdf_files):
                reader = PdfReader(pdf_path)
                for page in reader.pages:
                    writer.add_page(page)
                p = (i + 1) / total
                self.after(0, lambda v=p, n=i+1:
                    self.status.set(f"Procesando {n}/{total}…", ACCENT, "⚙️", v))
            with open(out_path, "wb") as f:
                writer.write(f)
            size_kb     = os.path.getsize(out_path) / 1024
            total_pages = sum(len(PdfReader(p).pages) for p in self.pdf_files)
            self.after(0, lambda: self._merge_done(out_path, total_pages, size_kb))
        except Exception as e:
            self.after(0, lambda: self._merge_error(str(e)))

    def _merge_done(self, out_path: str, pages: int, size_kb: float):
        self.status.stop_animation()
        self.status.set(
            f"✓ {pages} páginas • {size_kb:.1f} KB  →  {Path(out_path).name}",
            SUCCESS, "✅", 1.0
        )
        self.merge_btn.configure(state="normal", text="⬡  UNIR PDFs")
        messagebox.showinfo(
            "¡Listo!",
            f"PDF generado correctamente.\n\n"
            f"📄 Archivo: {Path(out_path).name}\n"
            f"📑 Páginas: {pages}\n"
            f"💾 Tamaño:  {size_kb:.1f} KB\n\n"
            f"— {DEV_NAME}  |  {DEV_CONTACT}"
        )
        if self.var_open.get():
            self._open_file(out_path)

    def _merge_error(self, error: str):
        self.status.stop_animation()
        self.status.set(f"Error: {error}", DANGER, "❌", 0)
        self.merge_btn.configure(state="normal", text="⬡  UNIR PDFs")
        messagebox.showerror("Error", f"No se pudo completar la unión:\n\n{error}")

    @staticmethod
    def _open_file(path: str):
        try:
            if sys.platform == "win32":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.run(["open", path])
            else:
                subprocess.run(["xdg-open", path])
        except Exception:
            pass


if __name__ == "__main__":
    app = PDFOrganizerApp()
    app.mainloop()