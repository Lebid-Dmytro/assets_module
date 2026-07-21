from odoo import _, api, fields, models
from odoo.exceptions import UserError


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    issue_ids = fields.One2many(
        'asset.issue',
        'equipment_id',
        string='Issue History',
    )
    days_on_issue = fields.Integer(
        string='Days on Issue',
        compute='_compute_days_on_issue',
        store=True,
    )
    has_active_issue = fields.Boolean(
        string='Has Active Issue',
        compute='_compute_has_active_issue',
    )

    def _get_active_issue(self):
        """Return the current active issue for this equipment."""
        self.ensure_one()
        return self.env['asset.issue'].search([
            ('equipment_id', '=', self.id),
            ('return_date', '=', False),
        ], limit=1)

    @api.depends('issue_ids.return_date')
    def _compute_has_active_issue(self):
        for equipment in self:
            equipment.has_active_issue = bool(
                equipment.issue_ids.filtered(lambda issue: not issue.return_date)
            )

    @api.depends('issue_ids.issue_date', 'issue_ids.return_date')
    def _compute_days_on_issue(self):
        today = fields.Date.context_today(self)
        active_issues = self.env['asset.issue'].search([
            ('equipment_id', 'in', self.ids),
            ('return_date', '=', False),
        ])
        active_by_equipment = {
            issue.equipment_id.id: issue for issue in active_issues
        }
        for equipment in self:
            active_issue = active_by_equipment.get(equipment.id)
            if active_issue and active_issue.issue_date:
                equipment.days_on_issue = (today - active_issue.issue_date).days
            else:
                equipment.days_on_issue = 0

    def write(self, vals):
        if not self.env.context.get('asset_issue_return'):
            for equipment in self:
                if not equipment._get_active_issue():
                    continue
                if 'equipment_assign_to' in vals and vals['equipment_assign_to'] != 'employee':
                    raise UserError(_(
                        'Return the equipment before changing "Used By".'
                    ))
                if 'department_id' in vals:
                    raise UserError(_(
                        'Return the equipment before changing assignment.'
                    ))
                if 'employee_id' in vals and not vals['employee_id']:
                    raise UserError(_(
                        'Return the equipment before removing the employee.'
                    ))
        return super().write(vals)

    def action_open_issue_wizard(self):
        self.ensure_one()
        if self._get_active_issue():
            raise UserError(_('This equipment is already issued to an employee.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Issue Equipment'),
            'res_model': 'asset.issue.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_equipment_id': self.id},
        }

    def action_return_equipment(self):
        today = fields.Date.context_today(self)
        issues_to_close = self.env['asset.issue']
        for equipment in self:
            active_issue = equipment._get_active_issue()
            if not active_issue:
                raise UserError(_('This equipment is not currently issued.'))
            issues_to_close |= active_issue
        issues_to_close.write({'return_date': today})
        self.with_context(asset_issue_return=True).write({
            'equipment_assign_to': 'employee',
            'employee_id': False,
        })
        return True
