# -*- coding: utf-8 -*-
import ipaddress
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class HrAttendanceAllowedNetwork(models.Model):
    _name = 'hr.attendance.allowed.network'
    _description = 'Allowed Office Network for Attendance'
    _order = 'name, id'

    name = fields.Char(
        string='Location / Network Name',
        required=True,
        help='Friendly office name shown on attendance logs (e.g., Head Office - TK Building).',
    )
    ip_address = fields.Char(
        string='IP Address or CIDR',
        required=True,
        help='Enter a single IP (e.g. 196.188.12.34) or a CIDR subnet (e.g. 192.168.1.0/24).',
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
        index=True,
    )
    active = fields.Boolean(default=True)
    notes = fields.Char(string='Notes')

    @api.constrains('ip_address')
    def _check_ip_address(self):
        for rec in self:
            raw = (rec.ip_address or '').strip()
            if not raw:
                raise ValidationError(_("Please enter a valid IP address or CIDR subnet."))
            try:
                ipaddress.ip_network(raw, strict=False)
            except ValueError:
                raise ValidationError(
                    _("Invalid IP address or CIDR range: '%s'. Examples: 196.188.12.34 or 192.168.1.0/24.") % raw
                )
