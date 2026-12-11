# -*- coding: utf-8 -*-
from odoo import models, fields, _
from odoo.http import request


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    attendance_allow_outside_office = fields.Boolean(
        related='company_id.attendance_allow_outside_office',
        readonly=False,
        string='Allow Outside-Office Attendance',
    )
    attendance_current_client_ip = fields.Char(
        string='Your Current Detected IP',
        compute='_compute_attendance_current_client_ip',
    )

    def _compute_attendance_current_client_ip(self):
        client_ip = self.env['hr.employee']._get_client_ip() or _('Unavailable')
        for rec in self:
            rec.attendance_current_client_ip = client_ip

    def action_open_allowed_attendance_networks(self):
        return {
            'type': 'ir.actions.act_window',
            'name': _('Allowed Office Networks'),
            'res_model': 'hr.attendance.allowed.network',
            'view_mode': 'list',
            'domain': [('company_id', '=', self.env.company.id)],
            'context': {'default_company_id': self.env.company.id},
        }

    def action_add_my_current_ip(self):
        client_ip = self.env['hr.employee']._get_client_ip()
        if not client_ip:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('IP Not Detected'),
                    'message': _('Could not detect your current IP address from the HTTP request.'),
                    'type': 'warning',
                    'sticky': False,
                },
            }

        Network = self.env['hr.attendance.allowed.network']
        existing = Network.search([
            ('company_id', '=', self.env.company.id),
            ('ip_address', '=', client_ip),
        ], limit=1)

        if existing:
            msg = _('IP %s is already in Allowed Office Networks (%s).') % (client_ip, existing.name)
            notif_type = 'info'
        else:
            Network.create({
                'name': _('Office Network (%s)') % client_ip,
                'ip_address': client_ip,
                'company_id': self.env.company.id,
            })
            msg = _('Added %s to Allowed Office Networks.') % client_ip
            notif_type = 'success'

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Allowed Office Networks'),
                'message': msg,
                'type': notif_type,
                'sticky': False,
            },
        }
