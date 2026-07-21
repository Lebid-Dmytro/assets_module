# assets_module / Employee Asset Issue

Odoo 19 module — issue and return equipment to employees.

## Dependencies

- `hr_maintenance` (Odoo 19; includes `maintenance`, `hr`)

## Models

- `maintenance.equipment` (extended) — Issue / Return buttons, days on issue
- `asset.issue` — issue history; one active issue per equipment (`@api.constrains`)

## Wizard

- `asset.issue.wizard` — select employee and issue date

## Docker

```bash
docker compose up -d
```

Open http://localhost:8069 and install **Employee Asset Issue** from Apps.

## Coverage

- Standard equipment from Maintenance
- Issue / Return workflow with history
- Days since issue date
- No double assignment
- Kanban history with group by equipment or employee
- PDF report: Print → **Asset Issue Act**
