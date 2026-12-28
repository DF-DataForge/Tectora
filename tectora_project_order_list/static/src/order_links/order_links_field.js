import { Component, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

/**
 * The purchase orders of a product on the order list per product, each as a
 * link that opens that order: a click on it does not count as a click on
 * the row (which opens the product). The value is [{ id, name }].
 */
export class OrderLinksField extends Component {
    static template = "tectora_project_order_list.OrderLinksField";
    props = useProps({ ...standardFieldProps });

    setup() {
        this.action = useService("action");
    }

    get orders() {
        return this.props.record.data[this.props.name] || [];
    }

    open(order) {
        return this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "purchase.order",
            res_id: order.id,
            views: [[false, "form"]],
        });
    }
}

export const orderLinksField = {
    component: OrderLinksField,
    supportedTypes: ["json"],
};

registry.category("fields").add("tectora_order_links", orderLinksField);
