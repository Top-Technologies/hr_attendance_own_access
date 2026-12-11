# -*- coding: utf-8 -*-
from odoo import models, fields


class ResCompany(models.Model):
    _inherit = 'res.company'

    attendance_allow_outside_office = fields.Boolean(
        string='Allow Outside-Office Attendance',
        default=False,
        help='When ON, employees can check in and check out from outside the configured office networks. '
             'When OFF, check-in/out is strictly restricted to the Allowed Office Networks list.',
    )
    attendance_allowed_network_ids = fields.One2many(
        'hr.attendance.allowed.network',
        'company_id',
        string='Allowed Office Networks',
    )
