from odoo import http
from odoo.http import request
from werkzeug.exceptions import BadRequest
from odoo.exceptions import ValidationError, AccessError
from datetime import datetime
import json


class BlueSaleApi(http.Controller):

    @http.route('/api/v1/sale-order', type='jsonrpc', auth='none', methods=['POST'], csrf=False)
    def create_sale_order(self, **kwargs):
        """
        Endpoint to create sale orders
        POST /api/v1/sale-order
        """
        try:
            access_token = request.httprequest.headers.get('Authorization')
            if not access_token:
                raise BadRequest('Access token missing')

            if access_token.startswith('Bearer '):
                access_token = access_token[7:]

            user_id = request.env["res.users.apikeys"]._check_credentials(scope='rpc', key=access_token)
            if not user_id:
                raise BadRequest('Access token invalid')

            request.update_env(user=user_id)

            try:
                data = json.loads(request.httprequest.data)
            except Exception:
                raise BadRequest('Error loading json data from request')

            sale_order = self._process_order_data(data)

            return {
                'order_id': sale_order.id,
                'status': sale_order.authorization_status,
                'name': sale_order.name
            }, 201

        except Exception as e:
            return {'error': str(e)}

    def _process_order_data(self, data):
        required_fields = ['partner_id', 'order_lines']
        for field in required_fields:
            if field not in data:
                return {
                    'error': f'Missing required field: {field}',
                    'code': 400
                }, 400

        partner = self._validate_partner(data['partner_id'])
        if not partner:
            return {
                'error': f'Customer with ID {data["partner_id"]} not found',
                'code': 404
            }, 404

        products_validation = self._validate_products(data['order_lines'])
        if not products_validation['valid']:
            raise BadRequest(str(products_validation['invalid_products']))

        sale_order = self._create_sale_order(data, partner.id)

        return sale_order

    def _validate_partner(self, partner_id):
        return request.env['res.partner'].sudo().browse(partner_id).exists()

    def _validate_products(self, order_lines):

        if not order_lines:
            return {'valid': True, 'invalid_products': []}

        product_ids = []
        lines_without_id = []

        for idx, line in enumerate(order_lines):
            if 'product_id' not in line:
                lines_without_id.append({'index': idx, 'line': line, 'error': 'product_id required'})
            else:
                product_ids.append(line['product_id'])

        if lines_without_id:
            return {'valid': False, 'invalid_products': lines_without_id}
        existing_products = request.env['product.product'].sudo().search([('id', 'in', product_ids)])
        existing_product_ids = set(existing_products.ids)

        invalid_products = []
        for product_id in product_ids:
            if product_id not in existing_product_ids:
                invalid_products.append({'product_id': product_id, 'error': f'Product ID {product_id} not found'})

        return {
            'valid': len(invalid_products) == 0,
            'invalid_products': invalid_products
        }

    def _create_sale_order(self, data, partner_id):
        order_lines = []
        for line in data['order_lines']:
            order_lines.append((0, 0, {
                'product_id': line['product_id'],
                'product_uom_qty': line.get('quantity', 1.0),
                'price_unit': line.get('price_unit', 0.0),
            }))

        sale_order_vals = {
            'partner_id': partner_id,
            'authorization_status': 'pending',
            'date_order': datetime.now(),
            'order_line': order_lines,
            'note': data.get('note', ''),
        }

        sale_order = request.env['sale.order'].sudo().create(sale_order_vals)

        return sale_order
