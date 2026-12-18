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

import logging

from odoo import api, models
from odoo.addons.base.models.ir_module import IrModuleModule

from ..brand import brand_markup, brand_text

_logger = logging.getLogger(__name__)


class IrModule(models.Model):
    _inherit = 'ir.module.module'

    @staticmethod
    def get_values_from_terp(terp):
        values = IrModuleModule.get_values_from_terp(terp)
        for key in ('shortdesc', 'summary', 'description'):
            values[key] = brand_text(values[key])
        if 'odoo.com' in (values['website'] or ''):
            values['website'] = ''
        return values

    @api.model
    def _intarvas_brand_targets(self):
        return [
            ('ir.module.module', ('shortdesc', 'summary')),
            ('ir.ui.menu', ('name',)),
            ('res.groups', ('name', 'comment')),
            ('res.company', ('report_header', 'report_footer', 'company_details')),
            ('digest.digest', ('name',)),
            ('digest.tip', ('name', 'tip_description')),
            ('mail.template', ('name', 'description', 'subject', 'body_html')),
            ('website.menu', ('name',)),
            ('blog.blog', ('name', 'subtitle', 'content')),
            ('blog.post', ('name', 'subtitle', 'teaser_manual', 'content')),
        ]

    @api.model
    def _intarvas_brand_write(self, records, names):
        langs = [code for code, _name in self.env['res.lang'].get_installed()]
        langs.sort(key=lambda code: code != 'en_US')
        for lang in langs:
            for record in records.with_context(lang=lang, no_cow=True):
                values = {}
                for name in names:
                    is_markup = name == 'arch_db' or record._fields[name].type == 'html'
                    value = (brand_markup if is_markup else brand_text)(record[name])
                    if value != record[name]:
                        values[name] = value
                if not values:
                    continue
                try:
                    with self.env.cr.savepoint():
                        record.write(values)
                except Exception:
                    _logger.warning("Branding skipped for %s", record, exc_info=True)
                    record.invalidate_recordset()

    @api.model
    def _intarvas_brand_records(self):
        for model, names in self._intarvas_brand_targets():
            if model in self.env:
                records = self.env[model].with_context(active_test=False).sudo().search([])
                self._intarvas_brand_write(records, names)
        self.env['ir.module.module'].sudo().search([('website', 'ilike', 'odoo.com')]).write({'website': False})

        params = self.env['ir.config_parameter'].sudo()
        if params.get_param('web.web_app_name', 'Odoo') == 'Odoo':
            params.set_param('web.web_app_name', 'intarvAS')

        self.env['website']._intarvas_brand_favicon()
        View = self.env['ir.ui.view'].with_context(active_test=False).sudo()
        views = self.env['website.page'].with_context(active_test=False).sudo().search([]).view_id
        views |= View.search([
            '|', ('key', '=', 'website.cookie_policy'),
            '&', ('website_id', '!=', False),
            '|', ('key', 'ilike', 'oe_structure'), ('key', 'ilike', 'footer'),
        ])
        names = ('arch_db', 'website_meta_title', 'website_meta_description', 'website_meta_keywords')
        self._intarvas_brand_write(views, names)
