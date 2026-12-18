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

BRAND = 'intarvAS'
BRAND_DOMAIN = 'intarvas.com'
URL_PREFIX = '/emr'

_OLD_URL = re.compile(r'^/odoo(?=[/?#]|$)')
_TEXT_RULES = [
    (re.compile(r'\bodoo\.com\b', re.I), BRAND_DOMAIN),
    (re.compile(r'\bOdooBot\b'), BRAND + ' Bot'),
    (re.compile(r'\bOdoo\b'), BRAND),
]
_MARKUP_RULES = [
    (re.compile(r'(?:Powered|Sent) by\s*<a\b[^>]*odoo\.com[^>]*>.*?</a>', re.S), ''),
    (re.compile(r'Never heard of Odoo\?.*?(?=Enjoy Odoo!)', re.S), ''),
    (re.compile(r'50,000\+ companies (?:run|trust) Odoo(?:(?:\s|<br[^>]*>)*to grow their businesses)?'),
     'Quality care starts here'),
    (re.compile(r'<img\b[^>]*\balt="Odoo[^>]*>'), ''),
    (re.compile(r'<a\b[^>]*odoo\.com[^>]*>(.*?)</a>', re.S), r'\1'),
]
_LABELS = (
    'string', 'help', 'title', 'placeholder', 'confirm', 'confirm-title', 'confirm-label',
    'alt', 'aria-label', 'data-tooltip', 'label',
)


def brand_url(url):
    return _OLD_URL.sub(URL_PREFIX, url) if isinstance(url, str) else url


def brand_text(text):
    if not isinstance(text, str) or 'odoo' not in text.lower():
        return text
    result = str(text)
    for pattern, value in _TEXT_RULES:
        result = pattern.sub(value, result)
    return Markup(result) if isinstance(text, Markup) else result


def brand_markup(markup):
    if not isinstance(markup, str) or 'odoo' not in markup.lower():
        return markup
    result = str(markup)
    for pattern, value in _MARKUP_RULES:
        result = pattern.sub(value, result)
    result = re.sub(r'(^|>)([^<>]+)', lambda m: m[1] + brand_text(m[2]), result)
    return Markup(result) if isinstance(markup, Markup) else result


def brand_arch(arch):
    for node in arch.iter():
        if not isinstance(node.tag, str):
            if node.tail:
                node.tail = brand_text(node.tail)
            continue
        if node.tag not in ('script', 'style') and node.text:
            node.text = brand_text(node.text)
        if node.tail:
            node.tail = brand_text(node.tail)
        for name in _LABELS:
            if name in node.attrib:
                node.set(name, brand_text(node.get(name)))
        if node.tag == 'a' and 'odoo.com' in (node.get('href') or ''):
            node.set('class', ('%s d-none' % node.get('class', '')).strip())
    return arch
