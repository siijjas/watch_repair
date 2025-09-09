# Copyright (c) 2023, dr and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt

class RepairOrder(Document):
	def validate(self):
		self.calculate_total_estimate()
		self.ensure_watch_master()
		self.sync_watch_fields()

	def sync_watch_fields(self):
		if self.watch:
			watch_master = frappe.get_doc("Watch Master", self.watch)
			if self.watch_brand != watch_master.watch_brand:
				self.watch_brand = watch_master.watch_brand
			if self.watch_model != watch_master.watch_model:
				self.watch_model = watch_master.watch_model
			self.watch_details = watch_master.full_name

	def ensure_watch_master(self):
		"""Ensure self.watch points to a Watch Master matching (watch_brand, watch_model).
		If missing, create it; if mismatched, realign to the correct Watch Master.
		"""
		if not (self.watch_brand and self.watch_model):
			return

		# If watch is set but brand/model don't match, clear it so we can realign
		if self.watch:
			wm_brand, wm_model = frappe.db.get_value(
				"Watch Master", self.watch, ["watch_brand", "watch_model"]
			) or (None, None)
			if wm_brand != self.watch_brand or wm_model != self.watch_model:
				self.watch = None

		# Find an existing Watch Master for this combination
		name = frappe.db.get_value(
			"Watch Master",
			{"watch_brand": self.watch_brand, "watch_model": self.watch_model},
			"name",
		)

		# Create if not found
		if not name:
			wm = frappe.get_doc(
				{
					"doctype": "Watch Master",
					"watch_brand": self.watch_brand,
					"watch_model": self.watch_model,
				}
			)
			wm.insert(ignore_permissions=True)
			name = wm.name

		self.watch = name
		full_name = frappe.db.get_value("Watch Master", name, "full_name")
		if full_name:
			self.watch_details = full_name

	def calculate_total_estimate(self):
		total = 0
		for item in self.get("repair_estimate_items", []):
			item.amount = flt(item.qty) * flt(item.rate)
			total += flt(item.amount)
		self.total_estimate_amount = total

	def create_sales_invoice(self):
		# This method will be called from a button click
		if self.status != "Ready":
			frappe.throw("Sales Invoice can only be created when Repair Order is Ready")

		# Get all repair logs linked to this repair order
		repair_logs = frappe.get_all(
			"Repair Log",
			filters={"repair_order": self.name, "docstatus": 1},
			fields=["name"]
		)

		if not repair_logs:
			frappe.throw("No submitted Repair Logs found for this Repair Order")

		# Create a new Sales Invoice
		invoice = frappe.new_doc("Sales Invoice")
		invoice.customer = self.customer
		invoice.repair_order = self.name

		# Add parts from all repair logs
		for log in repair_logs:
			repair_log = frappe.get_doc("Repair Log", log.name)

			# Add parts consumed
			for part in repair_log.parts_consumed:
				invoice.append("items", {
					"item_code": part.item_code,
					"qty": part.qty_used,
					"description": f"Part used in repair {self.name}"
				})

			# Add labor logged
			for labor in repair_log.labor_logged:
				invoice.append("items", {
					"item_code": labor.service_type,
					"qty": labor.hours_spent,
					"description": f"Labor for repair {self.name} by {labor.technician}"
				})

		invoice.insert()
		frappe.msgprint(f"Sales Invoice {invoice.name} created")
		return invoice

# Hook function for Sales Invoice validation

def validate_sales_invoice(doc, method):
	# Check if this invoice is linked to a repair order
	if doc.repair_order:
		# Ensure the repair order exists and is in Ready status
		repair_order = frappe.get_doc("Repair Order", doc.repair_order)
		if repair_order.status != "Ready" and repair_order.status != "Completed":
			frappe.throw(f"Sales Invoice can only be created for Repair Orders in Ready or Completed status. Current status: {repair_order.status}")
		
		# Ensure the customer matches
		if doc.customer != repair_order.customer:
			frappe.throw(f"Customer in Sales Invoice ({doc.customer}) does not match customer in Repair Order ({repair_order.customer})")
		
		# Optional: You could also validate that the items in the invoice match parts/labor from repair logs
		# This would require more complex logic to aggregate all parts and labor from all repair logs