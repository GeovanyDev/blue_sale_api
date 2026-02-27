# from odoo import models, fields, api


# class blue_sale_api(models.Model):
#     _name = 'blue_sale_api.blue_sale_api'
#     _description = 'blue_sale_api.blue_sale_api'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

