frappe.ui.form.on('Repair Order', {
    before_save: function(frm) {
        // Ensure 'watch' is set if both brand and model are selected
        if (!frm.doc.watch && frm.doc.watch_brand && frm.doc.watch_model) {
            frappe.call({
                method: 'frappe.client.get_list',
                args: {
                    doctype: 'Watch Master',
                    filters: {
                        watch_brand: frm.doc.watch_brand,
                        watch_model: frm.doc.watch_model
                    },
                    fields: ['name', 'full_name']
                },
                callback: function(r) {
                    if (r.message && r.message.length > 0) {
                        frm.set_value('watch', r.message[0].name);
                        frm.set_value('watch_name', r.message[0].full_name || r.message[0].name);
                    } else {
                        frappe.call({
                            method: 'frappe.client.insert',
                            args: {
                                doc: {
                                    doctype: 'Watch Master',
                                    watch_brand: frm.doc.watch_brand,
                                    watch_model: frm.doc.watch_model
                                }
                            },
                            callback: function(r) {
                                if (r.message) {
                                    frm.set_value('watch', r.message.name);
                                    frm.set_value('watch_name', r.message.full_name || r.message.name);
                                }
                            }
                        });
                    }
                }
            });
        }
    },
	refresh: function(frm) {
		// Add custom buttons based on status
		if (frm.doc.status === "Ready") {
			frm.add_custom_button(__('Create Sales Invoice'), function() {
				frappe.call({
					method: 'create_sales_invoice',
					doc: frm.doc,
					callback: function(r) {
						if (r.message) {
							var invoice = r.message;
							frappe.set_route('Form', 'Sales Invoice', invoice.name);
						}
					}
				});
			}, __('Create'));
		}
	},
	
	// Calculate total estimate amount when repair_estimate_items is updated
	repair_estimate_items_add: function(frm, cdt, cdn) {
		frm.call('calculate_total_estimate');
	},
	
	repair_estimate_items_remove: function(frm, cdt, cdn) {
		frm.call('calculate_total_estimate');
	}
});

// Child table calculations
frappe.ui.form.on('Repair Estimate Item', {
	qty: function(frm, cdt, cdn) {
		var row = locals[cdt][cdn];
		row.amount = row.qty * row.rate;
		frm.refresh_field('repair_estimate_items');
		frm.call('calculate_total_estimate');
	},
	
	rate: function(frm, cdt, cdn) {
		var row = locals[cdt][cdn];
		row.amount = row.qty * row.rate;
		frm.refresh_field('repair_estimate_items');
		frm.call('calculate_total_estimate');
	}
});

frappe.ui.form.on('Repair Order', {
    watch_brand: function(frm) {
        frm.set_value('watch_model', '');
        frm.fields_dict.watch_model.get_query = function(doc) {
            return {
                filters: {
                    watch_brand: doc.watch_brand
                }
            };
        };
    },

    watch_model: function(frm) {
        if (frm.doc.watch_brand && frm.doc.watch_model) {
            // Find or create Watch Master document
            frappe.call({
                method: 'frappe.client.get_list',
                args: {
                    doctype: 'Watch Master',
                    filters: {
                        watch_brand: frm.doc.watch_brand,
                        watch_model: frm.doc.watch_model
                    },
                    fields: ['name', 'full_name']
                },
                callback: function(r) {
                    if (r.message && r.message.length > 0) {
                        frm.set_value('watch', r.message[0].name);
                        frm.set_value('watch_name', r.message[0].full_name || r.message[0].name);
                    } else {
                        // Create a new Watch Master
                        frappe.call({
                            method: 'frappe.client.insert',
                            args: {
                                doc: {
                                    doctype: 'Watch Master',
                                    watch_brand: frm.doc.watch_brand,
                                    watch_model: frm.doc.watch_model
                                }
                            },
                            callback: function(r) {
                                if (r.message) {
                                    frm.set_value('watch', r.message.name);
                                    frm.set_value('watch_name', r.message.full_name || r.message.name);
                                }
                            }
                        });
                    }
                }
            });
        }
    },

    watch: function(frm) {
        if (frm.doc.watch) {
            frappe.db.get_doc('Watch Master', frm.doc.watch).then(function(doc) {
                frm.set_value('watch_name', doc.full_name || doc.name);
            });
        }
    },

    mobile_number: function(frm) {
        if (frm.doc.mobile_number) {
            frappe.call({
                method: 'frappe.client.get_list',
                args: {
                    doctype: 'Customer',
                    fields: ['name', 'customer_name', 'mobile_no'],
                    filters: { mobile_no: frm.doc.mobile_number },
                    limit_page_length: 1
                },
                callback: function(r) {
                    if (r.message && r.message.length > 0) {
                        frm.set_value('customer', r.message[0].name);
                        frm.set_value('customer_name', r.message[0].customer_name);
                    } else {
                        frappe.prompt([
                            {fieldname:'customer_name', label:'Customer Name', fieldtype:'Data', reqd:1}
                        ], function(values){
                            frappe.call({
                                method: 'frappe.client.insert',
                                args: {
                                    doc: {
                                        doctype: 'Customer',
                                        customer_name: values.customer_name,
                                        mobile_no: frm.doc.mobile_number
                                    }
                                },
                                callback: function(r) {
                                    frm.set_value('customer', r.message.name);
                                    frm.set_value('customer_name', r.message.customer_name);
                                }
                            });
                        }, 'Create New Customer', 'Create');
                    }
                }
            });
        }
    }
});