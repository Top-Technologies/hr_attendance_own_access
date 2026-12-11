# -*- coding: utf-8 -*-
{
    'name': 'HR Attendance: Own Attendance Access & Network Restriction',
    'version': '19.0.2.0.0',
    'category': 'Human Resources/Attendance',
    'summary': 'Dedicated Own Attendance security group with office IP/network restriction, manual IP configuration, and outside-office attendance toggle.',
    'description': """
HR Attendance: Own Attendance Access & Network Restriction
==========================================================
- Dedicated "Own Attendance" privilege level (No -> Own Attendance -> User -> Administrator).
- Manual IP / CIDR configuration under Attendances -> Configuration -> Allowed Office Networks.
- Global ON/OFF toggle in Attendances -> Configuration -> Settings to allow or block outside-office attendance.
- Per-employee override option ("Allow Outside-Office Attendance") on employee form.
- Enforced on both the interactive Attendance Punch Card (button disabled outside network) and the backend (blocks systray/RPC bypasses).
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
        'views/hr_attendance_network_views.xml',
        'views/res_config_settings_views.xml',
        'views/hr_employee_views.xml',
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
