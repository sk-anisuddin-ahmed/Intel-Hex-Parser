import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
from tkinter import ttk
from HexRead import Hex_Read

class HexParserApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.hexread = Hex_Read()
        self.file_path = ""
        self.output_path = ""
        self._build_ui()

    def _build_ui(self):
        self.title("Intel Hex Parser")
        self.geometry("520x240")
        self.resizable(width=False, height=False)

        header = ttk.Label(self, text="Intel Hex File Parser", font=("Segoe UI", 12, "bold"))
        header.pack(anchor="w", padx=16, pady=(14, 6))

        select_frame = ttk.Frame(self)
        select_frame.pack(fill="x", padx=16, pady=(6, 8))

        self.select_button = ttk.Button(select_frame, text="Select .hex file", command=self.select_file)
        self.select_button.pack(side="left")

        self.parse_button = ttk.Button(select_frame, text="Parse", command=self.parse_file, state="disabled")
        self.parse_button.pack(side="left", padx=8)

        self.file_label = ttk.Label(self, text="File: <none>")
        self.file_label.pack(anchor="w", padx=16, pady=(2, 6))

        self.output_label = ttk.Label(self, text="Output: <none>")
        self.output_label.pack(anchor="w", padx=16, pady=(2, 6))

        self.status_label = ttk.Label(self, text="Status: Idle")
        self.status_label.pack(anchor="w", padx=16, pady=(10, 6))

    def select_file(self):
        file_path = filedialog.askopenfilename(title="Select a Hex File", filetypes=[("Hex files", "*.hex")])
        if not file_path:
            return
        if not file_path.lower().endswith(".hex"):
            messagebox.showerror("Invalid file", "Please select a .hex file.")
            return
        self.file_path = file_path
        self.file_label.config(text=f"File: {self.file_path}")
        self.output_label.config(text="Output: <none>")
        self.status_label.config(text="Status: Ready")
        self.parse_button.config(state="normal")

    def parse_file(self):
        if not self.file_path:
            messagebox.showwarning("No file", "Please select a .hex file first.")
            return
        try:
            self.status_label.config(text="Status: Parsing...")
            self.update_idletasks()
            output_path = self.hexread.Hex_Decode(self.file_path)
            if not output_path:
                self.status_label.config(text="Status: No data decoded")
                self.output_label.config(text="Output: <none>")
                return
            self.output_path = str(output_path)
            self.output_label.config(text=f"Output: {self.output_path}")
            self.status_label.config(text="Status: Done")
        except Exception as exc:
            self.status_label.config(text="Status: Failed")
            messagebox.showerror("Parse error", f"Failed to parse file.\n{exc}")


if __name__ == "__main__":
    app = HexParserApp()
    app.mainloop()
