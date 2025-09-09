import frappe
from frappe.model.document import Document

class WatchMaster(Document):
    def before_save(self):
        if self.watch_brand and self.watch_model:
            watch_brand_name = frappe.db.get_value("Watch Brand", self.watch_brand, "watch_brand")
            watch_model_name = frappe.db.get_value("Watch Model", self.watch_model, "watch_model")
            self.full_name = f"{watch_brand_name} {watch_model_name}"

    def validate(self):
        # Ensure unique combination of brand and model
        if self.watch_brand and self.watch_model:
            existing = frappe.db.exists("Watch Master", {
                "watch_brand": self.watch_brand,
                "watch_model": self.watch_model,
                "name": ("!=", self.name)
            })
            if existing:
                frappe.throw(f"Watch with brand '{self.watch_brand}' and model '{self.watch_model}' already exists.")