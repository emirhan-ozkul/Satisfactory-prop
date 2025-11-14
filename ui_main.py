import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from data_manager import load_data, save_data

class SatisfactoryUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Satisfactory Planner")
        self.root.geometry("800x500")

        # Veriyi yükle
        self.data = load_data()

        # UI elemanlarını oluştur
        self.create_widgets()

    def create_widgets(self):
        # Sol tarafta kategori listesi
        self.category_frame = ttk.Frame(self.root)
        self.category_frame.pack(side="left", fill="y", padx=10, pady=10)

        ttk.Label(self.category_frame, text="Kategoriler").pack()
        self.category_listbox = tk.Listbox(self.category_frame, width=25)
        self.category_listbox.pack(fill="y")
        self.update_category_list()

        ttk.Button(self.category_frame, text="Kategori Ekle", command=self.add_category).pack(pady=5)

        # Sağda makine listesi
        self.machine_frame = ttk.Frame(self.root)
        self.machine_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        ttk.Label(self.machine_frame, text="Makineler").pack()
        self.machine_tree = ttk.Treeview(self.machine_frame, columns=("desc"), show="headings")
        self.machine_tree.heading("desc", text="Açıklama")
        self.machine_tree.pack(fill="both", expand=True)

        ttk.Button(self.machine_frame, text="Makine Ekle", command=self.add_machine).pack(pady=5)

    def update_category_list(self):
        self.category_listbox.delete(0, tk.END)
        for cat in self.data["categories"]:
            self.category_listbox.insert(tk.END, cat)

    def add_category(self):
        name = tk.simpledialog.askstring("Kategori Ekle", "Kategori adı:")
        if name:
            self.data["categories"].append(name)
            save_data(self.data)
            self.update_category_list()

    def add_machine(self):
        name = tk.simpledialog.askstring("Makine Adı", "Makine adı:")
        if not name:
            return

        desc = tk.simpledialog.askstring("Makine Açıklaması", "Açıklama gir:")
        if desc is None:
            desc = ""

        image_path = filedialog.askopenfilename(title="Makine Resmi Seç", filetypes=[("Resimler", "*.png;*.jpg;*.jpeg")])
        if not image_path:
            messagebox.showwarning("Uyarı", "Resim seçilmedi.")
            return

        # Yeni makineyi veriye ekle
        new_machine = {"name": name, "desc": desc, "image": image_path}
        self.data["machines"].append(new_machine)
        save_data(self.data)

        # Arayüzü güncelle
        self.machine_tree.insert("", tk.END, values=(f"{name} - {desc}"))

