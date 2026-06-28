# Frappe Event Bus — Examples

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

Ready-to-use example integrations and message templates for [Frappe Event Bus](https://github.com/wizardlabz/frappe-event-bus) and the [RabbitMQ provider](https://github.com/wizardlabz/frappe-event-bus-rabbitmq).

Each example is a real scenario — an ERPNext document event publishing a JSON message to RabbitMQ — with the exact **Message Template**, **Event Bus Rule**, and **RabbitMQ Connection/Destination** configuration.

## Prerequisites

```bash
bench get-app https://github.com/wizardlabz/frappe-event-bus --branch main
bench get-app https://github.com/wizardlabz/frappe-event-bus-rabbitmq --branch main
bench --site <your-site> install-app frappe_event_bus
bench --site <your-site> install-app frappe_event_bus_rabbitmq
bench --site <your-site> migrate
```

Then enable the bus in **Event Bus Settings** and make sure a RabbitMQ broker is reachable.

## Examples

| # | Scenario | Trigger | Exchange |
|---|----------|---------|----------|
| [01](examples/01-item-update-to-pos/) | Item update → POS | `Item` / `on_update` (variants only) | `fanout` |
| [02](examples/02-sales-order-submitted-to-analytics/) | Sales Order submitted → Analytics | `Sales Order` / `on_submit` | `topic` |
| [03](examples/03-delivery-note-to-queue/) | Delivery Note submitted → Queue | `Delivery Note` / `on_submit` | `direct` + declared queue |

## How to apply an example

**Option A — the UI.** Create the records described in each example's README:
1. A *RabbitMQ Event Bus Connection* (shared across examples).
2. A *RabbitMQ Event Bus Destination* (the exchange/queue).
3. An *Event Bus Message Template* (paste the Jinja body).
4. An *Event Bus Rule* (Reference DocType + Event Type + condition + template + a destination row pointing at the provider/connection/destination).

**Option B — the install script.** Create every example's records at once (idempotent):

```bash
bench --site <your-site> console < scripts/install_examples.py
# or copy the file onto the bench and:
bench --site <your-site> execute install_examples.install_all --kwargs "{'rabbitmq_host': 'localhost'}"
```

The script at [`scripts/install_examples.py`](scripts/install_examples.py) uses only the public Frappe API and the doctypes shipped by the two apps. It is idempotent — safe to re-run.

## Verifying delivery

After saving a matching document, watch **Event Bus Outbox Message** (status `Pending → Published`) and **Event Bus Delivery Attempt**. On the broker side, bind a queue to the example's exchange and consume — the rendered JSON payload should arrive.

## Repository layout

```
examples/
  01-item-update-to-pos/        README + message-template.json + rule.json
  02-sales-order-submitted-to-analytics/
  03-delivery-note-to-queue/
scripts/
  install_examples.py           create all example records (idempotent)
```

## License

[GPL-3.0](LICENSE) © WizardLabz
