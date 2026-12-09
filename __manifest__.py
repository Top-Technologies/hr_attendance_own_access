# -*- coding: utf-8 -*-
{
    'name': 'HR Attendance: Own Attendance Access',
    'version': '19.0.1.0.0',
    'category': 'Human Resources/Attendance',
    'summary': 'Dedicated Own Attendance security group with check-in/out capability, strictly restricting Management, Kiosk Mode, Reporting, and Configuration menus and preventing manual edits.',
    'description': """
HR Attendance: Own Attendance Access
====================================
Introduces a dedicated "Own Attendance" privilege level for the Attendances app:
- Access Levels: No -> Own Attendance -> User -> Administrator
- Users with "Own Attendance":
  - Can only view their own attendance records.
  - Can Check In and Check Out directly when accessing the Attendance module (via interactive card) and via top-bar systray.
  - Strict read-only access on attendance records (cannot edit, create manually, or delete).
  - Restricted from seeing Management, Kiosk Mode, Reporting, and Configuration menus.
""",
    'author': 'Top Tech',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'hr',
        'hr_attendance',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/hr_attendance_views.xml',
        'views/hr_attendance_menu_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'hr_attendance_own_access/static/src/components/attendance_punch_card/attendance_punch_card.scss',
            'hr_attendance_own_access/static/src/components/attendance_punch_card/attendance_punch_card.xml',
            'hr_attendance_own_access/static/src/components/attendance_punch_card/attendance_punch_card.js',
            'hr_attendance_own_access/static/src/views/my_attendance_list_view.xml',
            'hr_attendance_own_access/static/src/views/my_attendance_list_view.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
