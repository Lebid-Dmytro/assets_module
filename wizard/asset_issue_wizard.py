from odoo import fields, models


class AssetIssueWizard(models.TransientModel):
    _name = 'asset.issue.wizard'
    _description = 'Issue Equipment Wizard'

    equipment_id = fields.Many2one(
        'maintenance.equipment',
        string='Equipment',
        required=True,
    )
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
    )
    issue_date = fields.Date(
        string='Issue Date',
        required=True,
        default=fields.Date.context_today,
    )

    def action_confirm(self):
        self.ensure_one()
        equipment = self.equipment_id
        # Assign employee first — before creating the active issue record
        equipment.write({
            'equipment_assign_to': 'employee',
            'employee_id': self.employee_id.id,
        })
        self.env['asset.issue'].create({
            'equipment_id': equipment.id,
            'employee_id': self.employee_id.id,
            'issue_date': self.issue_date,
        })
        return {'type': 'ir.actions.act_window_close'}
