/** @odoo-module **/

export const URL_PREFIX = "/emr";

export function brandUrl(url) {
    return url.replace(/^(https?:\/\/[^/]+)?\/odoo(?=[/?#]|$)/, (match, origin = "") =>
        !origin || origin === window.location.origin ? origin + URL_PREFIX : match
    );
}

function brandLink(ev) {
    const link = ev.target.closest?.("a[href]");
    if (!link || link.closest("[contenteditable='true']")) {
        return;
    }
    const href = link.getAttribute("href");
    const url = brandUrl(href);
    if (url !== href) {
        link.setAttribute("href", url);
    }
}

for (const type of ["pointerover", "pointerdown", "focusin"]) {
    window.addEventListener(type, brandLink, true);
}
