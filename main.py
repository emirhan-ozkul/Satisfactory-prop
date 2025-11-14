import sys
import os
import json
import traceback
from PIL import Image
from PySide6.QtGui import QPixmap

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QListWidget, QLabel, QVBoxLayout, QWidget,
    QHBoxLayout, QPushButton, QFileDialog, QFrame, QDialog, QLineEdit,
    QTextEdit, QComboBox, QMessageBox, QInputDialog, QMenu
)
from PySide6.QtGui import QPixmap, QFont
from PySide6.QtCore import Qt

from machines_data import machines as seed_machines  #(liste of dicts)
from categories_data import categories as seed_categories




# --- DOSYA YOLU
def get_data_file():
    if getattr(sys, 'frozen', False):
        user_docs = os.path.join(os.path.expanduser("~"), "Documents", "SatisUI")
        os.makedirs(user_docs, exist_ok=True)
        return os.path.join(user_docs, "machine_data.json")
    else:
        return os.path.join(os.path.dirname(__file__), "machine_data.json")

DATA_FILE = get_data_file()


# ------------------------
# DIALOGS
# ------------------------
class RecipeDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yeni Tarife Ekle")
        self.setModal(True)
        self.setMinimumWidth(400)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Üretilen ürünün adı")

        self.ingredients_edit = QLineEdit()
        self.ingredients_edit.setPlaceholderText("Girdileri virgülle ayır")

        self.add_btn = QPushButton("Ekle")
        self.add_btn.clicked.connect(self.on_add)
        self.cancel_btn = QPushButton("İptal")
        self.cancel_btn.clicked.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Tarife Adı:"))
        layout.addWidget(self.name_edit)
        layout.addWidget(QLabel("Girdiler (virgülle ayrılmış):"))
        layout.addWidget(self.ingredients_edit)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.recipe = None

    def on_add(self):
        name = self.name_edit.text().strip()
        ing = [i.strip() for i in self.ingredients_edit.text().split(",") if i.strip()]
        if not name:
            QMessageBox.warning(self, "Hata", "Tarife adı boş olamaz.")
            return
        self.recipe = (name, ing)
        self.accept()


class AddMachineDialog(QDialog):
    def __init__(self, categories_list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yeni Makine Ekle")
        self.setMinimumWidth(600)
        self.categories_list = categories_list

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Makine adı")

        self.category_combo = QComboBox()
        self.category_combo.addItems(self.categories_list)

        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Makine açıklaması...")

        self.image_path = ""
        self.image_label = QLabel("Resim yok")
        self.image_label.setFixedSize(220, 140)
        self.image_label.setStyleSheet("border: 1px solid #555;")
        self.image_label.setAlignment(Qt.AlignCenter)

        self.image_btn = QPushButton("Resim Seç")
        self.image_btn.clicked.connect(self.select_image)

        self.recipes = {}
        self.recipe_list_widget = QListWidget()
        self.add_recipe_btn = QPushButton("Tarife Ekle")
        self.add_recipe_btn.clicked.connect(self.open_add_recipe_dialog)
        self.remove_recipe_btn = QPushButton("Seçili tarifeyi kaldır")
        self.remove_recipe_btn.clicked.connect(self.remove_selected_recipe)

        self.save_btn = QPushButton("Kaydet")
        self.save_btn.clicked.connect(self.on_save)
        self.cancel_btn = QPushButton("İptal")
        self.cancel_btn.clicked.connect(self.reject)

        left_layout = QVBoxLayout()
        left_layout.addWidget(QLabel("İsim:"))
        left_layout.addWidget(self.name_edit)
        left_layout.addWidget(QLabel("Kategori:"))
        left_layout.addWidget(self.category_combo)
        left_layout.addWidget(QLabel("Açıklama:"))
        left_layout.addWidget(self.desc_edit)

        img_layout = QVBoxLayout()
        img_layout.addWidget(self.image_label)
        img_layout.addWidget(self.image_btn)

        right_layout = QVBoxLayout()
        right_layout.addWidget(QLabel("Tarifler:"))
        right_layout.addWidget(self.recipe_list_widget)
        btns_small = QHBoxLayout()
        btns_small.addWidget(self.add_recipe_btn)
        btns_small.addWidget(self.remove_recipe_btn)
        right_layout.addLayout(btns_small)
        right_layout.addStretch()
        right_layout.addLayout(img_layout)

        top_layout = QHBoxLayout()
        top_layout.addLayout(left_layout, 2)
        top_layout.addLayout(right_layout, 1)

        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.save_btn)
        bottom_layout.addWidget(self.cancel_btn)

        main_layout = QVBoxLayout(self)
        main_layout.addLayout(top_layout)
        main_layout.addLayout(bottom_layout)

        self.added_machine = None

    def select_image(self):
        file, _ = QFileDialog.getOpenFileName(
            self, "Makine Resmi Seç", "", "Resimler (*.png *.jpg *.jpeg *.bmp)"
        )
        if file:
            self.image_path = file
            pix = QPixmap(file)
            if not pix.isNull():
                self.image_label.setPixmap(
                    pix.scaled(
                        self.image_label.size(),
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                )
            else:
                self.image_label.setText("Resim yüklenemedi")

    def open_add_recipe_dialog(self):
        dlg = RecipeDialog(self)
        if dlg.exec() == QDialog.Accepted and dlg.recipe:
            name, ingredients = dlg.recipe
            if name in self.recipes:
                QMessageBox.warning(self, "Uyarı", "Bu isimde bir tarife zaten var.")
                return
            self.recipes[name] = ingredients
            self.recipe_list_widget.addItem(f"{name} → {', '.join(ingredients)}")

    def remove_selected_recipe(self):
        item = self.recipe_list_widget.currentItem()
        if not item:
            return
        txt = item.text()
        key = txt.split("→")[0].strip()
        if key in self.recipes:
            del self.recipes[key]
        self.recipe_list_widget.takeItem(self.recipe_list_widget.row(item))

    def on_save(self):
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Hata", "Makine adı boş olamaz.")
            return
        cat = self.category_combo.currentText()
        desc = self.desc_edit.toPlainText().strip()
        machine = {
            "name": name,
            "category": cat,
            "description": desc,
            "recipes": {k: v for k, v in self.recipes.items()},
            "image_path": self.image_path or ""
        }
        self.added_machine = machine
        self.accept()

    def get_machine(self):
        return self.added_machine
    
    

    



# -------------------------
# APP
# -------------------------
class FactoryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Factory Planner - Fabric Tools")
        self.setMinimumSize(1000, 640)

        
        # UI elements
        self.category_list = QListWidget()
        self.category_list.itemClicked.connect(lambda it: self.load_machines_ui(it.text()))

        self.machine_list = QListWidget()
        self.machine_list.itemClicked.connect(self.show_machine_details)
        self.machine_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.machine_list.customContextMenuRequested.connect(self.open_machine_context_menu)


        self.image_label = QLabel("Resim")
        self.image_label.setFixedSize(300, 200)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("border: 1px solid #444;")

        self.title_label = QLabel("Seçili Makine")
        self.title_label.setFont(QFont("", 14, QFont.Bold))
        self.desc_label = QLabel("")
        self.desc_label.setWordWrap(True)
        self.recipes_label = QLabel("")
        self.recipes_label.setWordWrap(True)

        details_layout = QVBoxLayout()
        details_layout.addWidget(self.title_label)
        details_layout.addWidget(self.image_label)
        details_layout.addWidget(QLabel("<b>Açıklama:</b>"))
        details_layout.addWidget(self.desc_label)
        details_layout.addWidget(QLabel("<b>Tarifler:</b>"))
        details_layout.addWidget(self.recipes_label)
        details_layout.addStretch()

        details_frame = QFrame()
        details_frame.setLayout(details_layout)

        self.add_machine_btn = QPushButton("➕ Makine Ekle")
        self.add_machine_btn.clicked.connect(self.add_machine)
        self.add_category_btn = QPushButton("🗂️ Kategori Ekle")
        self.add_category_btn.clicked.connect(self.add_category)

        btns_layout = QHBoxLayout()
        btns_layout.addWidget(self.add_machine_btn)
        btns_layout.addWidget(self.add_category_btn)
        btns_layout.addStretch()

        main_layout = QHBoxLayout()
        main_layout.addWidget(self.category_list, 1)
        main_layout.addWidget(self.machine_list, 2)
        main_layout.addWidget(details_frame, 3)

        outer = QWidget()
        outer_layout = QVBoxLayout(outer)
        outer_layout.addLayout(main_layout)
        outer_layout.addLayout(btns_layout)

        self.setCentralWidget(outer)

        # --- Veri
        self.machines = self.load_machines_file()
        self.categories = list(seed_categories)
        self.category_list.addItems(self.categories)
        

        if self.category_list.count() > 0:
            first_item = self.category_list.item(0)
            self.category_list.setCurrentItem(first_item)
            self.load_machines_ui(first_item.text())
    

    # --- FILE I/O ---
    def load_machines_file(self):
        try:
            if os.path.exists(DATA_FILE):
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        print("[DEBUG] machines loaded from JSON (list).")
                        return {m["name"]: m for m in data if "name" in m}
                    if isinstance(data, dict) and "machines" in data:
                        print("[DEBUG] machines loaded from JSON (dict['machines']).")
                        return data["machines"]
                    print("[WARN] JSON format beklenenden farklı. Seed kullanılacak.")
            print("[DEBUG] JSON yok veya okunamadı. Seed kullanılacak.")
            return {m["name"]: m.copy() for m in seed_machines if "name" in m}
        except Exception as e:
            print("load_machines_file hata:", e)
            traceback.print_exc()
            return {m["name"]: m.copy() for m in seed_machines if "name" in m}

    def save_machines_file(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                # JSON formatını {"machines": {...}} şeklinde kaydet
                json.dump({"machines": self.machines}, f, ensure_ascii=False, indent=4)
            print(f"[INFO] machine data kaydedildi: {DATA_FILE}")
        except Exception as e:
            print("save_machines_file hata:", e)
            traceback.print_exc()
            QMessageBox.critical(self, "Kaydetme Hatası", f"Dosyaya kaydedilemedi:\n{e}")
            
    def delete_machine(self, item):
        name = item.text()
        machine = self.machines.get(name)
        if not machine:
            return

        reply = QMessageBox.question(
            self,
            "Silme Onayı",
            f"'{name}' makinesini silmek istediğinizden emin misiniz?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            del self.machines[name]
            self.save_machines_file()
            self.load_machines_ui(machine.get("category", ""))
            self.machine_list.clearSelection()
            self.title_label.setText("Seçili Makine")
            self.desc_label.setText("")
            self.recipes_label.setText("")
            self.image_label.setText("Resim yok")
            QMessageBox.information(self, "Silindi", f"'{name}' makinesi silindi!")


    def edit_machine(self, item):
        if not item:
            return
        name = item.text()
        machine = self.machines.get(name)
        if not machine:
            return

        dlg = AddMachineDialog(self.categories, self)

        # --- Mevcut verileri dialoga yükle ---
        dlg.name_edit.setText(machine.get("name", ""))
        dlg.category_combo.setCurrentText(machine.get("category", self.categories[0]))
        dlg.desc_edit.setText(machine.get("description", ""))
        dlg.image_path = machine.get("image", "")
        if dlg.image_path and os.path.exists(dlg.image_path):
            pix = QPixmap(dlg.image_path)
            if not pix.isNull():
                dlg.image_label.setPixmap(
                    pix.scaled(dlg.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                )

        # --- Recipes yükle ---
        dlg.recipes = {}
        for r in machine.get("recipes", []):
            out = r.get("name")
            ins = r.get("inputs", [])
            if out:
                dlg.recipes[out] = ins
                dlg.recipe_list_widget.addItem(f"{out} → {', '.join(ins)}")

        if dlg.exec() == QDialog.Accepted and dlg.added_machine:
            updated = dlg.added_machine

            # --- JSON formatını koruyarak kaydet ---
            self.machines[updated["name"]] = {
                "name": updated["name"],
                "category": updated["category"],
                "description": updated["description"],
                "image": updated["image_path"],
                "recipes": [
                    {"name": out, "inputs": ins, "outputs": [out]} 
                    for out, ins in updated["recipes"].items()
                ]
            }

            # --- if chance the machine name, remove old name ---
            if updated["name"] != name:
                del self.machines[name]

            self.save_machines_file()
            self.load_machines_ui(updated["category"])

            # --- Show new machines ---
            items = self.machine_list.findItems(updated["name"], Qt.MatchExactly)
            if items:
                new_item = items[0]
                self.machine_list.setCurrentRow(self.machine_list.row(new_item))
                self.show_machine_details(new_item)




    # --- UI support ---
    def open_machine_context_menu(self, pos):
        item = self.machine_list.itemAt(pos)
        if not item:
            return

        menu = QMenu()
        edit_action = menu.addAction("Düzenle")
        delete_action = menu.addAction("Sil")
        action = menu.exec(self.machine_list.mapToGlobal(pos))

        if action == edit_action:
            self.edit_machine(item)
        elif action == delete_action:
            self.delete_machine(item)

    def load_machines_ui(self, category_name):
        self.machine_list.clear()
        for name, m in self.machines.items():
            if m.get("category") == category_name:
                self.machine_list.addItem(name)

    def show_machine_details(self, item):
        if not item:
            return
        name = item.text()
        machine = self.machines.get(name, None)
        if not machine:
            return

        image_path = machine.get("image", "")
        if image_path and os.path.exists(image_path):
            pix = QPixmap(image_path)
            if not pix.isNull():
                self.image_label.setPixmap(
                    pix.scaled(
                        self.image_label.size(),
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                )
            else:
                self.image_label.setText("Resim yüklenemedi")
        else:
            self.image_label.setText("Resim yok")


        self.title_label.setText(machine.get("name", ""))
        self.desc_label.setText(machine.get("description", ""))

        recipes = machine.get("recipes", [])
        lines = []
        for r in recipes:
            out_list = r.get("outputs", [])
            in_list = r.get("inputs", [])
            if out_list:
                for out in out_list:
                    lines.append(f"• {out}: {', '.join(in_list)}")
        if lines:
            self.recipes_label.setText("\n".join(lines))
        else:
            self.recipes_label.setText("(Tarif yok)")

    def add_machine(self):
        dlg = AddMachineDialog(self.categories, self)
        if dlg.exec() == QDialog.Accepted:
            new_machine = dlg.get_machine()
            if not isinstance(new_machine, dict):
                QMessageBox.critical(self, "Hata", "Makine verisi alınamadı veya hatalı!")
                return

            name = new_machine["name"]
            if not name:
                QMessageBox.warning(self, "Hata", "Makine adı boş olamaz!")
                return

            if name in self.machines:
                reply = QMessageBox.question(
                    self,
                    "Üzerine Yaz",
                    f"{name} zaten mevcut. Üzerine yazılsın mı?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.No:
                    return

            self.machines[name] = {
                "name": name,
                "category": new_machine["category"],
                "description": new_machine["description"],
                "recipes": [
                    {"name": k, "inputs": v, "outputs": [k]}
                    for k, v in new_machine["recipes"].items()
                ],
                "image": new_machine.get("image_path", "")
            }

            self.save_machines_file()

            current_category = self.category_list.currentItem().text() if self.category_list.currentItem() else None
            if current_category == new_machine["category"]:
                self.load_machines_ui(current_category)

            QMessageBox.information(self, "Başarılı", f"{name} kaydedildi!")

    def add_category(self):
        text, ok = QInputDialog.getText(self, "Yeni Kategori", "Kategori adı:")
        if ok and text.strip():
            new_cat = text.strip()
            if new_cat in self.categories:
                QMessageBox.warning(self, "Zaten var", "Bu kategori zaten mevcut.")
                return
            self.categories.append(new_cat)
            self.category_list.addItem(new_cat)
            QMessageBox.information(self, "Eklendi", f"'{new_cat}' kategorisi eklendi.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FactoryApp()
    window.show()
    sys.exit(app.exec())
    
