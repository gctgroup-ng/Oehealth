##############################################################################
#    Copyright (C) 2015 - Present, intarvas (<https://www.intarvas.in>). All Rights Reserved
#    intarvas, Hospital Management Solutions

# Odoo Proprietary License v1.0
#
# This software and associated files (the "Software") may only be used (executed,
# modified, executed after modifications) if you have purchased a valid license
# from the authors, typically via Odoo Apps, intarvas.in, intarvas.com, or if you have received a written
# agreement from the authors of the Software.
#
# You may develop Odoo modules that use the Software as a library (typically
# by depending on it, importing it and using its resources), but without copying
# any source code or material from the Software. You may distribute those
# modules under the license of your choice, provided that this license is
# compatible with the terms of the Odoo Proprietary License (For example:
# LGPL, MIT, or proprietary licenses similar to this one).
#
# It is forbidden to publish, distribute, sublicense, or sell copies of the Software
# or modified copies of the Software.
#
# The above copyright notice and this permission notice must be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
# IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
# DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE,
# ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
# DEALINGS IN THE SOFTWARE.

##############################################################################


from odoo import http
from odoo.http import request
from odoo.addons.web.controllers.webmanifest import WebManifest

from ..brand import BRAND, URL_PREFIX, brand_text, brand_url
from .utils import is_intarvas_db


class IntarvasWebManifest(WebManifest):

    def _get_shortcuts(self):
        shortcuts = super()._get_shortcuts()
        if not is_intarvas_db():
            return shortcuts
        for shortcut in shortcuts:
            shortcut['url'] = brand_url(shortcut['url'])
            shortcut['description'] = brand_text(shortcut['description'])
        return shortcuts

    def _get_webmanifest(self):
        manifest = super()._get_webmanifest()
        if not is_intarvas_db():
            return manifest
        if manifest['name'] == 'Odoo':
            manifest['name'] = BRAND
        manifest['scope'] = URL_PREFIX
        manifest['start_url'] = URL_PREFIX
        if manifest.get('share_target'):
            manifest['share_target']['action'] = brand_url(manifest['share_target']['action'])
        manifest['icons'] = [{
            'src': '/intarvas/static/src/img/intarvas-icon-%s.png' % size,
            'sizes': size,
            'type': 'image/png',
        } for size in ['192x192', '512x512']]
        return manifest

    def _icon_path(self):
        if not is_intarvas_db():
            return super()._icon_path()
        return 'intarvas/static/src/img/intarvas-icon-192x192.png'

    @http.route()
    def service_worker(self):
        response = super().service_worker()
        if not is_intarvas_db():
            return response
        response.headers['Service-Worker-Allowed'] = URL_PREFIX
        body = response.get_data(as_text=True)
        for quote in ('"', "'", '`'):
            body = body.replace(quote + '/odoo', quote + URL_PREFIX)
        response.set_data(body)
        return response

    @http.route(['/odoo/offline', URL_PREFIX + '/offline'])
    def offline(self):
        return super().offline()
