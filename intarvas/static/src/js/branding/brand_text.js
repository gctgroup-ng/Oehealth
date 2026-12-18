/** @odoo-module **/

import { Dialog } from "@web/core/dialog/dialog";
import { ErrorDialog } from "@web/core/errors/error_dialogs";
import { TranslatedString } from "@web/core/l10n/translation";
import { registerTemplateProcessor } from "@web/core/templates";
import { patch } from "@web/core/utils/patch";

const BRAND = "intarvAS";

export function brandText(text) {
    return text
        .replace(/\bodoo\.com\b/gi, "intarvas.com")
        .replace(/\bOdooBot\b/g, `${BRAND} Bot`)
        .replace(/\bOdoo\b/g, BRAND);
}

const translate = TranslatedString.prototype.valueOf;
TranslatedString.prototype.valueOf = function () {
    const result = translate.call(this);
    const hasOdoo = /odoo/i.test(String.prototype.valueOf.call(this));
    return hasOdoo && typeof result === "string" ? brandText(result) : result;
};

Dialog.defaultProps.title = BRAND;

patch(ErrorDialog.prototype, {
    setup() {
        super.setup();
        if (this.props.traceback) {
            this.traceback = brandText(this.props.traceback);
        }
    },
});

const LABELS = /^(title|label|alt|placeholder|aria-label|tooltip|data-tooltip)$|\.translate$/;

registerTemplateProcessor((doc) => {
    const walker = doc.createTreeWalker(doc, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
        const node = walker.currentNode;
        if (node.nodeType === Node.TEXT_NODE) {
            if (/odoo/i.test(node.nodeValue)) {
                node.nodeValue = brandText(node.nodeValue);
            }
            continue;
        }
        for (const attribute of node.attributes) {
            if (LABELS.test(attribute.name) && /odoo/i.test(attribute.value)) {
                attribute.value = brandText(attribute.value);
            }
        }
        if (node.tagName === "a" && node.getAttribute("href")?.includes("odoo.com")) {
            node.setAttribute("class", `${node.getAttribute("class") || ""} d-none`.trim());
        }
    }
});
