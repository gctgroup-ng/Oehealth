/** @odoo-module **/

import { OutOfFocusService } from "@mail/core/common/out_of_focus_service";
import { browser } from "@web/core/browser/browser";
import { router, startRouter } from "@web/core/browser/router";
import { registry } from "@web/core/registry";
import { patch } from "@web/core/utils/patch";
import { WebClient } from "@web/webclient/webclient";
import { URL_PREFIX, brandUrl } from "./brand_links";

const isBackendPath = (path) => path === URL_PREFIX || path.startsWith(`${URL_PREFIX}/`);

function toCoreUrl(href) {
    const url = new URL(href);
    if (isBackendPath(url.pathname)) {
        url.pathname = `/odoo${url.pathname.slice(URL_PREFIX.length)}`;
    }
    return url;
}

patch(router, {
    stateToUrl() {
        return brandUrl(super.stateToUrl(...arguments));
    },
    urlToState(urlObj) {
        const url = toCoreUrl(urlObj.href);
        const { href, pathname } = url;
        const state = super.urlToState(url);
        if (url.href !== href) {
            urlObj.href = url.href;
        }
        if (pathname === "/web") {
            Object.assign(state, super.urlToState(toCoreUrl(url.href)));
        }
        return state;
    },
});

for (const method of ["pushState", "replaceState"]) {
    const original = window.history[method];
    window.history[method] = function (state, title, url) {
        return original.call(this, state, title, typeof url === "string" ? brandUrl(url) : url);
    };
}

if (/^\/odoo(\/|$)/.test(browser.location.pathname)) {
    window.history.replaceState(window.history.state, "", browser.location.href);
}
startRouter();

window.addEventListener("click", (ev) => {
    if (ev.defaultPrevented || ev.ctrlKey || ev.metaKey || ev.shiftKey) {
        return;
    }
    const link = ev.target.closest?.("a[href]");
    if (!link || link.target === "_blank" || ev.target.closest("[contenteditable]")) {
        return;
    }
    if (link.getAttribute("href").startsWith("#") || !isBackendPath(browser.location.pathname)) {
        return;
    }
    let url;
    try {
        url = new URL(brandUrl(link.href));
    } catch {
        return;
    }
    if (url.host !== browser.location.host || (url.pathname !== "/web" && !isBackendPath(url.pathname))) {
        return;
    }
    ev.preventDefault();
    const nextState = router.urlToState(url);
    setTimeout(() => window.dispatchEvent(new PopStateEvent("popstate", { state: { nextState } })));
});

patch(WebClient.prototype, {
    registerServiceWorker() {
        const { serviceWorker } = navigator;
        if (!serviceWorker) {
            return;
        }
        serviceWorker.getRegistrations().then((registrations) => {
            for (const registration of registrations) {
                if (new URL(registration.scope).pathname === "/odoo") {
                    registration.unregister();
                }
            }
        });
        const register = serviceWorker.register;
        serviceWorker.register = (url, options) =>
            register.call(serviceWorker, url, { ...options, scope: URL_PREFIX });
        try {
            super.registerServiceWorker();
        } finally {
            delete serviceWorker.register;
        }
    },
});

patch(OutOfFocusService.prototype, {
    sendNotification(params) {
        const icon = params.icon?.includes("/odoobot_transparent.png")
            ? "/intarvas/static/src/img/intarvas_bot.png"
            : params.icon;
        return super.sendNotification({ ...params, icon });
    },
});

const services = registry.category("services");

const pwaService = services.get("pwa");
const startPwa = pwaService.start;
pwaService.start = function () {
    const state = startPwa.apply(this, arguments);
    state.startUrl = brandUrl(state.startUrl);
    return state;
};

const titleService = services.get("title");
const startTitle = titleService.start;
titleService.start = function () {
    const service = startTitle.apply(this, arguments);
    const fixTitle = () => {
        document.title = document.title.replace(/^(\(\d+\) )?Odoo$/, "$1intarvAS");
    };
    for (const method of ["setParts", "setCounters"]) {
        const original = service[method];
        service[method] = (...args) => {
            original(...args);
            fixTitle();
        };
    }
    return service;
};

registry
    .category("isTopWindowURL")
    .add("intarvas.backend", ({ pathname }) => Boolean(pathname) && isBackendPath(pathname));
