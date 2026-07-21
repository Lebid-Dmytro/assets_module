{
    'name': 'Employee Asset Issue',
    'version': '19.0.1.0.0',
    'summary': 'Issue and return equipment to employees with history and PDF act.',
    'depends': ['hr_maintenance'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/asset_issue_wizard_views.xml',
        'views/asset_issue_views.xml',
        'views/maintenance_equipment_views.xml',
        'report/asset_issue_report.xml',
    ],
    'installable': True,
    'license': 'LGPL-3',
}
