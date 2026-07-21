from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class AssetIssue(models.Model):
    _name = 'asset.issue'
    _description = 'Asset Issue History'
    _order = 'issue_date desc, id desc'

    equipment_id = fields.Many2one(
        'maintenance.equipment',
        string='Equipment',
        required=True,
        ondelete='restrict',
    )
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        ondelete='restrict',
    )
    issue_date = fields.Date(
        string='Issue Date',
        required=True,
        default=fields.Date.context_today,
    )
    return_date = fields.Date(string='Return Date')
    days_in_use = fields.Integer(
        string='Days in Use',
        compute='_compute_days_in_use',
        store=True,
    )

    @api.depends('issue_date', 'return_date')
    def _compute_days_in_use(self):
        today = fields.Date.context_today(self)
        for record in self:
            if not record.issue_date:
                record.days_in_use = 0
                continue
            end_date = record.return_date or today
            record.days_in_use = (end_date - record.issue_date).days

    @api.constrains('equipment_id', 'return_date')
    def _check_single_active_issue(self):
        for record in self:
            if record.return_date:
                continue
            duplicate = self.search([
                ('equipment_id', '=', record.equipment_id.id),
                ('return_date', '=', False),
                ('id', '!=', record.id),
            ], limit=1)
            if duplicate:
                raise ValidationError(_(
                    'Equipment "%(equipment)s" is already issued to an employee.',
                    equipment=record.equipment_id.display_name,
                ))
