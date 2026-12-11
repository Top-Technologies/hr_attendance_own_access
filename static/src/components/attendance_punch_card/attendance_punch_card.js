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
            isCheckingNetwork: false,
            errorMessage: "",
            deviceTrackingEnabled: false,
            isNetworkAllowed: false,
            isOnOfficeNetwork: false,
            allowOutsideOffice: false,
            clientIp: "",
            matchedLocation: "",
        });

        onWillStart(async () => {
            await this.loadCardData();
        });
    }

    _applyCardData(data) {
        this.state.has_employee = true;
        this.state.employee_name = data.employee_name;
        this.state.checkedIn = data.attendance_state === "checked_in";
        this.state.hoursTodayFormatted = this.floatTimeFormatter(data.hours_today || 0);
        this.state.avatarUrl = `/web/image/hr.employee.public/${data.employee_id}/avatar_128`;
        this.state.deviceTrackingEnabled = Boolean(data.device_tracking_enabled);
        this.state.isNetworkAllowed = Boolean(data.is_network_allowed);
        this.state.isOnOfficeNetwork = Boolean(data.is_on_office_network);
        this.state.allowOutsideOffice = Boolean(data.allow_outside_office);
        this.state.clientIp = data.client_ip || "";
        this.state.matchedLocation = data.matched_location || "";

        if (data.last_check_in) {
            const dt = deserializeDateTime(data.last_check_in);
            this.state.lastCheckInTime = dt.toLocaleString(DateTime.TIME_SIMPLE);
        } else {
            this.state.lastCheckInTime = "";
        }
    }

    async loadCardData() {
        try {
            const data = await this.orm.call("hr.employee", "get_my_attendance_card_data", []);
            if (!data.has_employee) {
                this.state.has_employee = false;
                this.state.errorMessage = data.message;
                return;
            }
            this._applyCardData(data);
        } catch (error) {
            console.error("Error loading attendance punch card data:", error);
            this.state.has_employee = false;
            this.state.errorMessage = _t("Unable to load attendance status.");
        }
    }

    async onRecheckNetwork() {
        if (this.state.isCheckingNetwork) {
            return;
        }
        this.state.isCheckingNetwork = true;
        try {
            await this.loadCardData();
            if (this.state.isNetworkAllowed) {
                this.notification.add(_t("Office network verified. You can now check in/out."), {
                    type: "success",
                    sticky: false,
                });
            } else {
                this.notification.add(_t("Still outside the allowed office network."), {
                    type: "warning",
                    sticky: false,
                });
            }
        } finally {
            this.state.isCheckingNetwork = false;
        }
    }

    async onPunchClicked() {
        if (this.state.isLoading || !this.state.isNetworkAllowed) {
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

                this._applyCardData(updatedData);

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
                await this.loadCardData();
            } finally {
                this.state.isLoading = false;
            }
        };

        // Only request browser GPS when outside office network with remote access enabled
        if (!this.state.isOnOfficeNetwork && this.state.deviceTrackingEnabled && navigator.geolocation) {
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
