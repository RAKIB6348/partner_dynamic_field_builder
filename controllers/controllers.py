# -*- coding: utf-8 -*-
# from odoo import http


# class PartnerDynamicFieldBuilder(http.Controller):
#     @http.route('/partner_dynamic_field_builder/partner_dynamic_field_builder', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/partner_dynamic_field_builder/partner_dynamic_field_builder/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('partner_dynamic_field_builder.listing', {
#             'root': '/partner_dynamic_field_builder/partner_dynamic_field_builder',
#             'objects': http.request.env['partner_dynamic_field_builder.partner_dynamic_field_builder'].search([]),
#         })

#     @http.route('/partner_dynamic_field_builder/partner_dynamic_field_builder/objects/<model("partner_dynamic_field_builder.partner_dynamic_field_builder"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('partner_dynamic_field_builder.object', {
#             'object': obj
#         })

