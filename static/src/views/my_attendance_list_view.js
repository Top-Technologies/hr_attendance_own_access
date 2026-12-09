/** @odoo-module **/

import { registry } from "@web/core/registry";
import { listView } from "@web/views/list/list_view";
import { ListRenderer } from "@web/views/list/list_renderer";
import { AttendancePunchCard } from "../components/attendance_punch_card/attendance_punch_card";

export class MyAttendanceListRenderer extends ListRenderer {
    static template = "hr_attendance_own_access.MyAttendanceListRenderer";
    static components = {
        ...ListRenderer.components,
        AttendancePunchCard,
    };

    async onAttendancePunched() {
        if (this.props.list) {
            await this.props.list.load();
        }
    }
}

export const myAttendanceListView = {
    ...listView,
    Renderer: MyAttendanceListRenderer,
};

registry.category("views").add("my_attendance_list_view", myAttendanceListView);
