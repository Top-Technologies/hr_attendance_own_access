# -*- coding: utf-8 -*-
import ipaddress
from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.http import request


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    allow_outside_office_attendance = fields.Boolean(
        string='Allow Outside-Office Attendance',
        default=False,
        groups='hr_attendance.group_hr_attendance_manager',
        help='Allow this specific employee to check in and check out even when outside the configured office networks.',
    )

    @api.model
    def _get_client_ip(self):
        """Extract the client IP address from the current HTTP request."""
        if not request or not getattr(request, 'httprequest', None):
            return False
        forwarded_for = request.httprequest.headers.get('X-Forwarded-For')
        if forwarded_for:
            first_ip = forwarded_for.split(',')[0].strip()
            if first_ip:
                return first_ip
        return request.httprequest.remote_addr or False

    def _check_attendance_network(self):
        """Evaluate whether the current HTTP request is allowed to punch attendance."""
        self.ensure_one()
        company = self.company_id or self.env.company
        client_ip = self._get_client_ip()
        allow_outside_global = bool(company.sudo().attendance_allow_outside_office)
        allow_outside_employee = bool(self.sudo().allow_outside_office_attendance)

        is_on_office_network = False
        matched_location = False

        if client_ip:
            try:
                ip_obj = ipaddress.ip_address(client_ip.strip())
                networks = self.env['hr.attendance.allowed.network'].sudo().search([
                    ('company_id', '=', company.id),
                    ('active', '=', True),
                ])
                for net in networks:
                    try:
                        cidr = ipaddress.ip_network(net.ip_address.strip(), strict=False)
                        if ip_obj in cidr:
                            is_on_office_network = True
                            matched_location = net.name
                            break
                    except ValueError:
                        continue
            except ValueError:
                pass

        is_allowed = is_on_office_network or allow_outside_global or allow_outside_employee
        return {
            'is_allowed': is_allowed,
            'is_on_office_network': is_on_office_network,
            'allow_outside_global': allow_outside_global,
            'allow_outside_employee': allow_outside_employee,
            'client_ip': client_ip or '',
            'matched_location': matched_location or False,
        }

    def _attendance_action_change(self, geo_information=None):
        """Enforce network restriction on both custom punch card and native systray punches."""
        # Skip network enforcement if called outside an HTTP request (e.g., cron or biometric sync scripts)
        if request and getattr(request, 'httprequest', None) and not self.env.context.get('skip_network_check'):
            for employee in self:
                net_status = employee._check_attendance_network()
                if not net_status['is_allowed']:
                    ip_display = net_status['client_ip'] or _('Unknown IP')
                    raise UserError(
                        _(
                            "Check-in and Check-out are restricted to the office network.\n"
                            "Your current IP (%s) is not in the allowed office networks. "
                            "Please connect to the office Wi-Fi or contact your administrator."
                        ) % ip_display
                    )

                # Populate location from matched office network when available
                geo_information = dict(geo_information or {})
                if net_status['matched_location']:
                    geo_information['location'] = net_status['matched_location']
                elif not geo_information.get('location'):
                    geo_information['location'] = _("Outside Office (%s)") % (net_status['client_ip'] or _('Remote'))
                if net_status['client_ip'] and not geo_information.get('ip_address'):
                    geo_information['ip_address'] = net_status['client_ip']

        return super(HrEmployee, self.sudo())._attendance_action_change(geo_information=geo_information)

    @api.model
    def get_my_attendance_card_data(self):
        """Fetch real-time attendance status, stats, and network eligibility for the logged-in employee."""
        employee = self.env.user.employee_id
        if not employee:
            return {
                'has_employee': False,
                'message': _("No employee profile found for your user account. Please contact HR or your system administrator."),
            }

        net_status = employee._check_attendance_network()
        return {
            'has_employee': True,
            'employee_id': employee.id,
            'employee_name': employee.name,
            'attendance_state': employee.attendance_state or 'checked_out',
            'hours_today': employee.hours_today or 0.0,
            'last_check_in': employee.last_check_in or False,
            'last_attendance_worked_hours': employee.last_attendance_worked_hours or 0.0,
            'device_tracking_enabled': bool(employee.company_id.attendance_device_tracking),
            'is_network_allowed': net_status['is_allowed'],
            'is_on_office_network': net_status['is_on_office_network'],
            'allow_outside_office': net_status['allow_outside_global'] or net_status['allow_outside_employee'],
            'client_ip': net_status['client_ip'],
            'matched_location': net_status['matched_location'],
        }

    @api.model
    def attendance_manual_punch(self, latitude=False, longitude=False):
        """RPC method to check in/out from the interactive attendance card."""
        employee = self.env.user.employee_id
        if not employee:
            raise UserError(_("No employee record is linked to your user account. Please contact your administrator."))

        net_status = employee._check_attendance_network()
        if not net_status['is_allowed']:
            ip_display = net_status['client_ip'] or _('Unknown IP')
            raise UserError(
                _(
                    "Check-in and Check-out are restricted to the office network.\n"
                    "Your current IP (%s) is not allowed. Please connect to the office Wi-Fi."
                ) % ip_display
            )

        geo_info = {
            'mode': 'manual',
            'ip_address': net_status['client_ip'] or False,
        }

        if net_status['matched_location']:
            geo_info['location'] = net_status['matched_location']
        elif latitude or longitude:
            try:
                location = self.env['base.geocoder']._get_localisation(latitude, longitude)
            except Exception:
                location = _("Outside Office (%s)") % (net_status['client_ip'] or _('Remote'))
            geo_info.update({
                'latitude': latitude,
                'longitude': longitude,
                'location': location,
            })
        else:
            geo_info['location'] = _("Outside Office (%s)") % (net_status['client_ip'] or _('Remote'))

        employee._attendance_action_change(geo_information=geo_info)
        return self.get_my_attendance_card_data()
