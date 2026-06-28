# 03 — Delivery Note submitted → Queue (direct)

Publish a **Delivery Note** message on submit straight to a durable **declared queue** via a `direct` exchange. Use this when there is exactly one consumer (e.g. a shipping/logistics worker) and you want the queue created and bound automatically.

## When it fires

- **Reference DocType:** `Delivery Note`
- **Event:** `on_submit`
- **Condition:** *(none)*

## Message Template — `DeliveryNoteSubmitted`

```jinja
{
  "message_type": "DeliveryNoteSubmitted",
  "name": {{ doc.name | tojson }},
  "customer": {{ doc.customer | tojson }},
  "posting_date": {{ doc.posting_date | tojson }},
  "set_warehouse": {{ doc.set_warehouse | tojson }},
  "total_qty": {{ doc.total_qty }}
}
```

See [`message-template.json`](message-template.json).

## RabbitMQ Destination

| Field | Value |
|-------|-------|
| Exchange | `erp.logistics` |
| Exchange Type | `direct` |
| Routing Key | `delivery_note.submitted` |
| Declare Exchange | ✓ |
| Durable Exchange | ✓ |
| Queue Name | `logistics.delivery_notes` |
| Declare Queue | ✓ |
| Durable Queue | ✓ |
| Bind Queue | ✓ |
| Persistent Message | ✓ |

With **Declare Queue** + **Bind Queue**, the provider creates `logistics.delivery_notes` and binds it to `erp.logistics` with routing key `delivery_note.submitted` on first publish — no manual broker setup needed.

## Rule

`Delivery Note Submitted to Logistics` → template `DeliveryNoteSubmitted` → destination provider `rabbitmq`, connection `Example RabbitMQ`, destination `Logistics Delivery Notes (queue)`. See [`rule.json`](rule.json).

## Try it

Submit a Delivery Note → the message is published to `erp.logistics` and delivered into the durable `logistics.delivery_notes` queue, ready for your worker to consume.
