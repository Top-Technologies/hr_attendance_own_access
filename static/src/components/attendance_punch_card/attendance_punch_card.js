/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { registry } from "@web/core/registry";
import { deserializeDateTime } from "@web/core/l10n/dates";
import { _t } from "@web/core/l10n/translation";
const { DateTime } = luxon;

export class AttendancePunchCard extends Component {
    static template = "hr_attendance_own_access.AttendancePunchCard";
    static props = {
        onPunch: { type: Function, optional: true },
    };

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.floatTimeFormatter = registry.category("formatters").get("float_time");

        this.state = useState({
            has_employee: false,
            employee_name: "",
            checkedIn: false,
            hoursTodayFormatted: "00:00",
            lastCheckInTime: "",
            avatarUrl: "/web/static/img/placeholder.png",
            isLoading: false,
            errorMessage: "",
            deviceTrackingEnabled: false,
        });

        onWillStart(async () => {
            await this.loadCardData();
        });
    }

    async loadCardData() {
        try {
            const data = await this.orm.call("hr.employee", "get_my_attendance_card_data", []);
            if (!data.has_employee) {
                this.state.has_employee = false;
                this.state.errorMessage = data.message;
                return;
            }

            this.state.has_employee = true;
            this.state.employee_name = data.employee_name;
            this.state.checkedIn = data.attendance_state === "checked_in";
            this.state.hoursTodayFormatted = this.floatTimeFormatter(data.hours_today || 0);
            this.state.avatarUrl = `/web/image/hr.employee.public/${data.employee_id}/avatar_128`;
            this.state.deviceTrackingEnabled = Boolean(data.device_tracking_enabled);

            if (data.last_check_in) {
                const dt = deserializeDateTime(data.last_check_in);
                this.state.lastCheckInTime = dt.toLocaleString(DateTime.TIME_SIMPLE);
            } else {
                this.state.lastCheckInTime = "";
            }
        } catch (error) {
            console.error("Error loading attendance punch card data:", error);
            this.state.has_employee = false;
            this.state.errorMessage = _t("Unable to load attendance status.");
        }
    }

    async onPunchClicked() {
        if (this.state.isLoading) {
            return;
        }

        this.state.isLoading = true;

        const performPunch = async (latitude = false, longitude = false) => {
            try {
                const updatedData = await this.orm.call(
                    "hr.employee",
                    "attendance_manual_punch",
                    [],
                    { latitude, longitude }
                );

                this.state.checkedIn = updatedData.attendance_state === "checked_in";
                this.state.hoursTodayFormatted = this.floatTimeFormatter(updatedData.hours_today || 0);

                if (updatedData.last_check_in) {
                    const dt = deserializeDateTime(updatedData.last_check_in);
                    this.state.lastCheckInTime = dt.toLocaleString(DateTime.TIME_SIMPLE);
                }

                const actionMsg = this.state.checkedIn
                    ? _t("Successfully checked in!")
                    : _t("Successfully checked out!");

                this.notification.add(actionMsg, {
                    type: "success",
                    sticky: false,
                });

                if (this.props.onPunch) {
                    await this.props.onPunch();
                }
            } catch (err) {
                console.error("Punch error:", err);
                const message = err?.data?.message || err?.message || _t("Check in/out failed.");
                this.notification.add(message, {
                    type: "danger",
                    sticky: false,
                });
            } finally {
                this.state.isLoading = false;
            }
        };

        if (this.state.deviceTrackingEnabled && navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                async ({ coords: { latitude, longitude } }) => {
                    await performPunch(latitude, longitude);
                },
                async () => {
                    await performPunch(false, false);
                },
                { enableHighAccuracy: true, timeout: 8000, maximumAge: 0 }
            );
        } else {
            await performPunch(false, false);
        }
    }
}
