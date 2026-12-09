# -*- coding: utf-8 -*-
from odoo import models, api, _
from odoo.exceptions import AccessError


class HrAttendance(models.Model):
    _inherit = 'hr.attendance'

    @api.model_create_multi
    def create(self, vals_list):
        # Prevent manual attendance creation by users with only "Own Attendance" access
        if not self.env.su and self.env.user.has_group('hr_attendance_own_access.group_hr_attendance_own') and not self.env.user.has_group('hr_attendance.group_hr_attendance_user'):
            raise AccessError(_("You do not have permission to manually create attendance records. Please use the Check In / Check Out button."))
        return super().create(vals_list)

    def write(self, vals):
        # Prevent manual attendance editing by users with only "Own Attendance" access
        if not self.env.su and self.env.user.has_group('hr_attendance_own_access.group_hr_attendance_own') and not self.env.user.has_group('hr_attendance.group_hr_attendance_user'):
            raise AccessError(_("You do not have permission to edit attendance records."))
        return super().write(vals)

    def unlink(self):
        # Prevent manual attendance deletion by users with only "Own Attendance" access
        if not self.env.su and self.env.user.has_group('hr_attendance_own_access.group_hr_attendance_own') and not self.env.user.has_group('hr_attendance.group_hr_attendance_user'):
            raise AccessError(_("You do not have permission to delete attendance records."))
        return super().unlink()
