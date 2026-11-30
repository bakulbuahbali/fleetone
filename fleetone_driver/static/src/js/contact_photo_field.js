/** @odoo-module **/

import { Component, xml, useState, onMounted, onWillUpdateProps, onWillUnmount, useExternalListener } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

// Photo display only. Its URL belongs to the selected Contact, never the Driver
// binary endpoint or an automatic-initials avatar. No data is written here.
export class FleetOneContactPhoto extends Component {
    static props = { ...standardFieldProps };
    static template = xml`
        <div class="o_field_image fleetone_contact_photo_preview">
            <img t-if="photoURL" t-att-src="photoURL" alt="Driver Contact photo"
                 decoding="async"/>
        </div>`;

    setup() {
        this.orm = useService("orm");
        this.state = useState({ url: this.validURL(this.props.record.data[this.props.name]) });
        this.requestSerial = 0;
        this.lastPartnerId = this.partnerId(this.props);
        this.lastFieldURL = this.props.record.data[this.props.name];
        onMounted(() => this.refresh(this.props));
        onWillUpdateProps((next) => {
            if (this.partnerId(next) !== this.lastPartnerId ||
                next.record.data[next.name] !== this.lastFieldURL) {
                this.refresh(next);
            }
        });
        onWillUnmount(() => { this.requestSerial++; });
        useExternalListener(window, "focus", () => this.refresh(this.props));
    }

    partnerId(props) {
        const partner = props.record.data.partner_id;
        return partner && (partner.id || (Array.isArray(partner) ? partner[0] : false));
    }

    validURL(value) {
        return typeof value === "string" &&
            /^\/web\/image\/res\.partner\/\d+\/image_1920\?unique=[a-f0-9]{64}$/.test(value)
            ? value : "";
    }

    get photoURL() {
        return this.state.url;
    }

    async refresh(props) {
        const partnerId = this.partnerId(props);
        const previousPartner = this.lastPartnerId;
        this.lastFieldURL = props.record.data[props.name];
        this.lastPartnerId = partnerId;
        const serial = ++this.requestSerial;
        if (partnerId !== previousPartner) {
            this.state.url = "";
        }
        if (!partnerId) {
            this.state.url = "";
            return;
        }
        try {
            const url = await this.orm.call("fleetone.driver", "get_contact_photo_preview", [partnerId]);
            if (serial === this.requestSerial) {
                this.state.url = this.validURL(url);
            }
        } catch {
            if (serial === this.requestSerial) {
                this.state.url = "";
            }
        }
    }
}

registry.category("fields").add("fleetone_contact_photo", {
    component: FleetOneContactPhoto,
    supportedTypes: ["char"],
    // Keep the component mounted when a restored form still has an empty URL.
    isEmpty: () => false,
    fieldDependencies: [{ name: "partner_id", type: "many2one", relation: "res.partner" }],
});
