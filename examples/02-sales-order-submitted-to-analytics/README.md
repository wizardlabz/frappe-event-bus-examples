# 02 — Sales Order submitted → Analytics (topic)

Publish a full **Sales Order** message when an order is submitted, to a **topic** exchange so analytics/data-warehouse consumers can subscribe by routing-key pattern (e.g. `sales_order.#`).

## When it fires

- **Reference DocType:** `Sales Order`
- **Event:** `on_submit`
- **Condition:** *(none — every submission)*

## Message Template — `SalesOrderSubmitted`

```jinja
{
  "message_type": "SalesOrderSubmitted",
  "name": {{ doc.name | tojson }},
  "customer": {{ doc.customer | tojson }},
  "transaction_date": {{ doc.transaction_date | tojson }},
  "currency": {{ doc.currency | tojson }},
  "grand_total": {{ doc.grand_total }},
  "items": [
    {%- for item in doc.items %}
    {"item_code": {{ item.item_code | tojson }}, "qty": {{ item.qty }}, "rate": {{ item.rate }}}{% if not loop.last %},{% endif %}
    {%- endfor %}
  ]
}
```

See [`message-template.json`](message-template.json).

## RabbitMQ Destination

| Field | Value |
|-------|-------|
| Exchange | `erp.sales` |
| Exchange Type | `topic` |
| Routing Key | `sales_order.submitted` |
| Declare Exchange | ✓ |
| Durable Exchange | ✓ |
| Persistent Message | ✓ |

Consumers bind with patterns like `sales_order.*` or `sales_order.#`.

## Rule

`Sales Order Submitted to Analytics` → template `SalesOrderSubmitted` → destination provider `rabbitmq`, connection `Example RabbitMQ`, destination `Analytics Sales (topic)`, routing key `sales_order.submitted`. See [`rule.json`](rule.json).

> The routing key can live on the **RabbitMQ Destination** or be overridden per rule-destination row; this example sets it on both for clarity.

## Try it

Submit a Sales Order → an Outbox Message is created and published to `erp.sales` with routing key `sales_order.submitted`.
