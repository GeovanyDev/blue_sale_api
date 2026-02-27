# from odoo import http


# class BlueSaleApi(http.Controller):
#     @http.route('/blue_sale_api/blue_sale_api', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/blue_sale_api/blue_sale_api/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('blue_sale_api.listing', {
#             'root': '/blue_sale_api/blue_sale_api',
#             'objects': http.request.env['blue_sale_api.blue_sale_api'].search([]),
#         })

#     @http.route('/blue_sale_api/blue_sale_api/objects/<model("blue_sale_api.blue_sale_api"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('blue_sale_api.object', {
#             'object': obj
#         })

