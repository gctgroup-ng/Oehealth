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


import re

from markupsafe import Markup

from odoo.addons.web.controllers.database import Database

from ..brand import BRAND


class IntarvasDatabase(Database):

    def _render_template(self, **d):
        page = str(super()._render_template(**d))
        for old, new in (
            ('<title>Odoo</title>', '<title>%s</title>' % BRAND),
            ('/web/static/img/favicon.ico', '/intarvas/static/src/img/favicon.ico'),
            ('your Odoo database manager', 'your database manager'),
            ('databases, Odoo needs', 'databases, %s needs' % BRAND),
        ):
            page = page.replace(old, new)
        page = re.sub(
            r'<img src="/web/static/img/logo2\.png"[^>]*>',
            '<img src="/intarvas/static/description/Intarvas_logo.svg" alt="%s" '
            'class="img-fluid d-block mx-auto my-5" style="max-width: 320px"/>' % BRAND,
            page,
        )
        page = re.sub(
            r'some data may be sent to Odoo online services\..*?</a>\.',
            'some data may be sent to online services.',
            page, flags=re.S,
        )
        return Markup(page)
