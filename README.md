# Watch Repair

A Frappe application for managing watch repair operations.

## Features

### Repair Order
- Track customer watch repair requests
- Record watch details and reported problems
- Create repair estimates with parts and labor
- Assign technicians to repairs
- Generate quotations for customer approval
- Workflow-based status tracking

### Repair Log
- Record parts consumed during repairs
- Track labor hours spent by technicians
- Automatically create stock entries for consumed parts
- Generate sales invoices for completed repairs

## Usage

1. Create a new Repair Order when a customer brings in a watch for repair
2. Record the watch details and reported problem
3. Diagnose the issue and create a repair estimate
4. Generate a quotation for customer approval
5. Once approved, assign a technician and start the repair
6. Create Repair Logs to track parts used and labor hours
7. When repair is complete, mark the order as Ready
8. Generate a Sales Invoice for billing
9. Mark the order as Completed when payment is received

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app watch_repair
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/watch_repair
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
