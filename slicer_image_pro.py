import os
import math
import threading
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD
from PIL import Image
import pillow_avif

Image.MAX_IMAGE_PIXELS = None


class ImageSlicerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Slicer Image Pro")
        self.root.geometry("700x750")

        self.image_path = None
        self.img = None

        self.create_widgets()

    def create_widgets(self):

        # Drag & Drop Area
        self.drop_label = tk.Label(self.root, text="Drag & Drop Image Here",
                                   width=60, height=4, bg="#eeeeee")
        self.drop_label.pack(pady=10)

        self.drop_label.drop_target_register(DND_FILES)
        self.drop_label.dnd_bind("<<Drop>>", self.drop_image)

        tk.Button(self.root, text="Or Select Image",
                  command=self.select_image).pack(pady=5)

        self.image_info = tk.Label(self.root, text="No image selected")
        self.image_info.pack(pady=5)

        # Base Name
        tk.Label(self.root, text="Base Output Name:").pack(pady=5)
        self.base_name_entry = tk.Entry(self.root)
        self.base_name_entry.pack()

        # Format
        tk.Label(self.root, text="Output Format:").pack(pady=5)
        self.format_var = tk.StringVar(value="WEBP")
        ttk.Combobox(self.root, textvariable=self.format_var,
                     values=["PNG", "JPG", "WEBP", "AVIF"]).pack()

        # Quality
        tk.Label(self.root, text="Quality (1-100):").pack(pady=5)
        self.quality_entry = tk.Entry(self.root)
        self.quality_entry.insert(0, "90")
        self.quality_entry.pack()

        # Height
        tk.Label(self.root, text="Height تقسیم:").pack(pady=10)
        self.height_mode = tk.StringVar(value="none")
        ttk.Combobox(self.root, textvariable=self.height_mode,
                     values=["none", "pixel", "count"]).pack()
        self.height_value = tk.Entry(self.root)
        self.height_value.pack()

        # Width
        tk.Label(self.root, text="Width تقسیم:").pack(pady=10)
        self.width_mode = tk.StringVar(value="none")
        ttk.Combobox(self.root, textvariable=self.width_mode,
                     values=["none", "pixel", "count"]).pack()
        self.width_value = tk.Entry(self.root)
        self.width_value.pack()

        # Progress
        self.progress = ttk.Progressbar(self.root, length=500, mode="determinate")
        self.progress.pack(pady=15)

        # Start Button
        tk.Button(self.root, text="Start Slicing",
                  command=self.start_thread).pack(pady=10)

    def drop_image(self, event):
        path = event.data.strip("{}")
        self.load_image(path)

    def select_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.avif")]
        )
        if path:
            self.load_image(path)

    def load_image(self, path):
        try:
            self.image_path = path
            self.img = Image.open(path)
            w, h = self.img.size
            self.image_info.config(
                text=f"{os.path.basename(path)}  |  {w}px × {h}px")
        except:
            messagebox.showerror("Error", "Invalid image!")

    def start_thread(self):
        threading.Thread(target=self.slice_image).start()

    def slice_image(self):
        if not self.img:
            messagebox.showerror("Error", "Select image first!")
            return

        base_name = self.base_name_entry.get()
        if not base_name:
            messagebox.showerror("Error", "Enter base name!")
            return

        fmt = self.format_var.get()
        quality = int(self.quality_entry.get())

        width, height = self.img.size

        # Height slices
        h_slices = self.calculate_slices(
            self.height_mode.get(), self.height_value.get(), height)

        # Width slices
        w_slices = self.calculate_slices(
            self.width_mode.get(), self.width_value.get(), width)

        total = len(h_slices) * len(w_slices)
        self.progress["maximum"] = total
        self.progress["value"] = 0

        output_folder = os.path.join(
            os.path.dirname(self.image_path), "Slices")
        os.makedirs(output_folder, exist_ok=True)

        counter = 0

        for row, (top, bottom) in enumerate(h_slices, 1):
            for col, (left, right) in enumerate(w_slices, 1):

                crop = self.img.crop((left, top, right, bottom))

                filename = f"{base_name}_{row:02d}_{col:02d}.{fmt.lower()}"
                save_path = os.path.join(output_folder, filename)

                if fmt == "PNG":
                    crop.save(save_path, format="PNG")
                else:
                    crop.save(save_path, format=fmt, quality=quality)

                counter += 1
                self.progress["value"] = counter
                self.root.update_idletasks()

        messagebox.showinfo("Done", "Slicing completed!")

    def calculate_slices(self, mode, value, total_size):
        if mode == "none":
            return [(0, total_size)]

        value = int(value)

        if mode == "pixel":
            return [(i, min(i + value, total_size))
                    for i in range(0, total_size, value)]

        if mode == "count":
            step = math.ceil(total_size / value)
            return [(i, min(i + step, total_size))
                    for i in range(0, total_size, step)]


if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = ImageSlicerApp(root)
    root.mainloop()