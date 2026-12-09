# -*- coding: utf-8 -*-
import math
from odoo import models, api, _
from odoo.exceptions import UserError

HEAD_OFFICE_LAT = 9.0365148
HEAD_OFFICE_LON = 38.7745785
HEAD_OFFICE_RADIUS_METERS = 500


def _haversine_meters(lat1, lon1, lat2, lon2):
    r = 6371000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    return r * 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    def _attendance_action_change(self, geo_information=None):
        """Allow own attendance users to punch in and out using automated sudo privilege."""
        return super(HrEmployee, self.sudo())._attendance_action_change(geo_information=geo_information)

    @api.model
    def get_my_attendance_card_data(self):
        """Fetch real-time attendance status and stats for the logged-in employee."""
        employee = self.env.user.employee_id
        if not employee:
            return {
                'has_employee': False,
                'message': _("No employee profile found for your user account. Please contact HR or your system administrator."),
            }

        return {
            'has_employee': True,
            'employee_id': employee.id,
            'employee_name': employee.name,
            'attendance_state': employee.attendance_state or 'checked_out',
            'hours_today': employee.hours_today or 0.0,
            'last_check_in': employee.last_check_in or False,
            'last_attendance_worked_hours': employee.last_attendance_worked_hours or 0.0,
            'device_tracking_enabled': bool(employee.company_id.attendance_device_tracking),
        }

    @api.model
    def attendance_manual_punch(self, latitude=False, longitude=False):
        """RPC method to check in/out from the interactive attendance card."""
        employee = self.env.user.employee_id
        if not employee:
            raise UserError(_("No employee record is linked to your user account. Please contact your administrator."))

        geo_info = None
        if latitude or longitude:
            if _haversine_meters(latitude, longitude, HEAD_OFFICE_LAT, HEAD_OFFICE_LON) <= HEAD_OFFICE_RADIUS_METERS:
                latitude = HEAD_OFFICE_LAT
                longitude = HEAD_OFFICE_LON
                location = _("Head Office (TK Building)")
            else:
                try:
                    location = self.env['base.geocoder']._get_localisation(latitude, longitude)
                except Exception:
                    location = _("Unknown")
            geo_info = {
                'mode': 'manual',
                'latitude': latitude,
                'longitude': longitude,
                'location': location,
            }

        employee._attendance_action_change(geo_information=geo_info)
        return self.get_my_attendance_card_data()
