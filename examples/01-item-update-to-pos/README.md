# 01 — Item update → POS (fanout)

Publish a compact "variant updated" message every time an enabled **Item variant** is updated, so a POS (or any number of consumers) can keep its catalogue in sync. A **fanout** exchange broadcasts the message to every bound queue.

## When it fires

- **Reference DocType:** `Item`
- **Event:** `on_update`
- **Condition:** `doc.variant_of and not doc.disabled` — only enabled variants.

## Message Template — `UpdateVariantMessage`

```jinja
{
  "message_type": "UpdateVariantMessage",
  "name": {{ doc.name | tojson }},
  "item_code": {{ doc.item_code | tojson }},
  "item_name": {{ doc.item_name | tojson }},
  "variant_of": {{ doc.variant_of | tojson }},
  "brand": {{ doc.brand | tojson }},
  "disabled": {{ doc.disabled | int }},
  "modified": {{ doc.modified | tojson }}
}
```

See [`message-template.json`](message-template.json) for the full record.

## RabbitMQ Destination

| Field | Value |
|-------|-------|
| Exchange | `erp.items` |
| Exchange Type | `fanout` |
| Declare Exchange | ✓ |
| Durable Exchange | ✓ |
| Persistent Message | ✓ |

Routing key is ignored for `fanout`. Bind any queue to `erp.items` to receive every variant update.

## Rule

`Update Variant to POS` → template `UpdateVariantMessage` → one destination: provider `rabbitmq`, your connection, destination `POS Items (fanout)`. See [`rule.json`](rule.json).

## Try it

1. Apply this example (UI or the install script in the repo root README).
2. Open an Item that is a variant (`variant_of` set) and is not disabled, change a field, save.
3. An **Event Bus Outbox Message** appears and flips to `Published`; the JSON lands in any queue bound to `erp.items`.
