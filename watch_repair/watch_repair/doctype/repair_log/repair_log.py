# Copyright (c) 2023, dr and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class RepairLog(Document):
	def on_submit(self):
		self.create_stock_entry()
	
	def create_stock_entry(self):
		"""Create a Stock Entry for parts consumed"""
		if not self.parts_consumed:
			return
		
		stock_entry = frappe.new_doc("Stock Entry")
		stock_entry.stock_entry_type = "Material Issue"
		stock_entry.purpose = "Material Issue"
		stock_entry.repair_log = self.name
		stock_entry.repair_order = self.repair_order
		
		for part in self.parts_consumed:
			if not part.qty_used or not part.source_warehouse:
				continue
			
			stock_entry.append("items", {
				"item_code": part.item_code,
				"qty": part.qty_used,
				"s_warehouse": part.source_warehouse,
				"expense_account": frappe.db.get_value("Company", stock_entry.company, "stock_adjustment_account"),
				"cost_center": frappe.db.get_value("Company", stock_entry.company, "cost_center")
			})
		
		if stock_entry.items:
			stock_entry.insert()
			stock_entry.submit()
			frappe.msgprint(f"Stock Entry {stock_entry.name} created and submitted")
	
	def on_cancel(self):
		# Cancel linked stock entries
		stock_entries = frappe.get_all(
			"Stock Entry",
			filters={
				"repair_log": self.name,
				"docstatus": 1
			}
		)
		
		for se in stock_entries:
			stock_entry = frappe.get_doc("Stock Entry", se.name)
			stock_entry.cancel()
			frappe.msgprint(f"Stock Entry {stock_entry.name} cancelled")

# Hook function for Stock Entry validation
def validate_stock_entry(doc, method):
	# Check if this stock entry is linked to a repair log
	if hasattr(doc, 'repair_log') and doc.repair_log:
		# Ensure the repair log exists and is submitted
		repair_log = frappe.get_doc("Repair Log", doc.repair_log)
		if repair_log.docstatus != 1:
			frappe.throw(f"Stock Entry can only be created for submitted Repair Log {doc.repair_log}")
		
		# Ensure the items match what's in the repair log
		repair_items = {item.item_code: item.qty_used for item in repair_log.parts_consumed}
		
		for item in doc.items:
			if item.item_code in repair_items:
				if item.qty > repair_items[item.item_code]:
					frappe.throw(f"Quantity for item {item.item_code} exceeds the quantity in Repair Log")