"""Create all Frappe Event Bus example records (idempotent).

Requires the `frappe_event_bus` and `frappe_event_bus_rabbitmq` apps installed on
the site. Run with::

    bench --site <site> execute install_examples.install_all \\
        --kwargs "{'rabbitmq_host': 'localhost'}"

or paste the body into ``bench --site <site> console``. Re-running is safe: each
record is created only if it does not already exist.
"""

from __future__ import annotations

import frappe

CONNECTION_NAME = "Example RabbitMQ"

TEMPLATES: list[dict] = [
	{
		"template_name": "UpdateVariantMessage",
		"message_type": "UpdateVariantMessage",
		"version": "1",
		"description": "Compact variant-updated message for POS catalogue sync.",
		"jinja_template": (
			"{\n"
			'  "message_type": "UpdateVariantMessage",\n'
			"  \"name\": {{ doc.name | tojson }},\n"
			"  \"item_code\": {{ doc.item_code | tojson }},\n"
			"  \"item_name\": {{ doc.item_name | tojson }},\n"
			"  \"variant_of\": {{ doc.variant_of | tojson }},\n"
			"  \"brand\": {{ doc.brand | tojson }},\n"
			"  \"disabled\": {{ doc.disabled | int }},\n"
			"  \"modified\": {{ doc.modified | tojson }}\n"
			"}"
		),
	},
	{
		"template_name": "SalesOrderSubmitted",
		"message_type": "SalesOrderSubmitted",
		"version": "1",
		"description": "Full sales order message published on submit for analytics.",
		"jinja_template": (
			"{\n"
			'  "message_type": "SalesOrderSubmitted",\n'
			"  \"name\": {{ doc.name | tojson }},\n"
			"  \"customer\": {{ doc.customer | tojson }},\n"
			"  \"transaction_date\": {{ doc.transaction_date | tojson }},\n"
			"  \"currency\": {{ doc.currency | tojson }},\n"
			"  \"grand_total\": {{ doc.grand_total }},\n"
			'  "items": [\n'
			"    {%- for item in doc.items %}\n"
			'    {"item_code": {{ item.item_code | tojson }}, "qty": {{ item.qty }}, '
			'"rate": {{ item.rate }}}{% if not loop.last %},{% endif %}\n'
			"    {%- endfor %}\n"
			"  ]\n"
			"}"
		),
	},
	{
		"template_name": "DeliveryNoteSubmitted",
		"message_type": "DeliveryNoteSubmitted",
		"version": "1",
		"description": "Delivery note message published on submit to a logistics queue.",
		"jinja_template": (
			"{\n"
			'  "message_type": "DeliveryNoteSubmitted",\n'
			"  \"name\": {{ doc.name | tojson }},\n"
			"  \"customer\": {{ doc.customer | tojson }},\n"
			"  \"posting_date\": {{ doc.posting_date | tojson }},\n"
			"  \"set_warehouse\": {{ doc.set_warehouse | tojson }},\n"
			"  \"total_qty\": {{ doc.total_qty }}\n"
			"}"
		),
	},
]

DESTINATIONS: list[dict] = [
	{
		"destination_name": "POS Items (fanout)",
		"exchange": "erp.items",
		"exchange_type": "fanout",
		"routing_key": "",
		"declare_exchange": 1,
		"durable_exchange": 1,
		"persistent_message": 1,
	},
	{
		"destination_name": "Analytics Sales (topic)",
		"exchange": "erp.sales",
		"exchange_type": "topic",
		"routing_key": "sales_order.submitted",
		"declare_exchange": 1,
		"durable_exchange": 1,
		"persistent_message": 1,
	},
	{
		"destination_name": "Logistics Delivery Notes (queue)",
		"exchange": "erp.logistics",
		"exchange_type": "direct",
		"routing_key": "delivery_note.submitted",
		"declare_exchange": 1,
		"durable_exchange": 1,
		"queue_name": "logistics.delivery_notes",
		"declare_queue": 1,
		"durable_queue": 1,
		"bind_queue": 1,
		"persistent_message": 1,
	},
]

RULES: list[dict] = [
	{
		"rule_name": "Update Variant to POS",
		"reference_doctype": "Item",
		"event_type": "on_update",
		"condition": "doc.variant_of and not doc.disabled",
		"message_template": "UpdateVariantMessage",
		"description": "Broadcast enabled variant updates to POS via a fanout exchange.",
		"destination": "POS Items (fanout)",
		"routing_key": "",
	},
	{
		"rule_name": "Sales Order Submitted to Analytics",
		"reference_doctype": "Sales Order",
		"event_type": "on_submit",
		"condition": "",
		"message_template": "SalesOrderSubmitted",
		"description": "Publish every submitted Sales Order to a topic exchange for analytics.",
		"destination": "Analytics Sales (topic)",
		"routing_key": "sales_order.submitted",
	},
	{
		"rule_name": "Delivery Note Submitted to Logistics",
		"reference_doctype": "Delivery Note",
		"event_type": "on_submit",
		"condition": "",
		"message_template": "DeliveryNoteSubmitted",
		"description": "Publish submitted Delivery Notes to a durable logistics queue.",
		"destination": "Logistics Delivery Notes (queue)",
		"routing_key": "delivery_note.submitted",
	},
]


def _ensure(doctype: str, name: str, values: dict) -> str:
	"""Insert a document if it does not already exist; return its name."""
	if frappe.db.exists(doctype, name):
		return name
	doc = frappe.get_doc({"doctype": doctype, **values})
	doc.insert(ignore_permissions=True)
	return doc.name


def install_all(
	rabbitmq_host: str = "localhost",
	rabbitmq_port: int = 5672,
	username: str = "guest",
	password: str = "guest",
	virtual_host: str = "/",
) -> dict:
	"""Create the example connection, templates, destinations and rules."""
	created = {"connection": CONNECTION_NAME, "templates": [], "destinations": [], "rules": []}

	_ensure(
		"RabbitMQ Event Bus Connection",
		CONNECTION_NAME,
		{
			"connection_name": CONNECTION_NAME,
			"enabled": 1,
			"host": rabbitmq_host,
			"port": rabbitmq_port,
			"virtual_host": virtual_host,
			"username": username,
			"password": password,
		},
	)

	for tmpl in TEMPLATES:
		created["templates"].append(
			_ensure("Event Bus Message Template", tmpl["template_name"], {**tmpl, "enabled": 1})
		)

	for dest in DESTINATIONS:
		created["destinations"].append(
			_ensure(
				"RabbitMQ Event Bus Destination",
				dest["destination_name"],
				{**dest, "connection": CONNECTION_NAME},
			)
		)

	for rule in RULES:
		created["rules"].append(
			_ensure(
				"Event Bus Rule",
				rule["rule_name"],
				{
					"rule_name": rule["rule_name"],
					"enabled": 1,
					"reference_doctype": rule["reference_doctype"],
					"event_type": rule["event_type"],
					"condition": rule["condition"],
					"message_template": rule["message_template"],
					"description": rule["description"],
					"destinations": [
						{
							"enabled": 1,
							"provider": "rabbitmq",
							"connection": CONNECTION_NAME,
							"destination": rule["destination"],
							"routing_key": rule["routing_key"],
						}
					],
				},
			)
		)

	settings = frappe.get_doc("Event Bus Settings")
	if not settings.enabled:
		settings.enabled = 1
		settings.save(ignore_permissions=True)

	frappe.db.commit()
	return created
