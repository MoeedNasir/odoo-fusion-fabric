from odoo import models, fields, api


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    garment_type = fields.Selection([
        ('tshirt', 'T-Shirt'),
        ('hoodie', 'Hoodie'),
        ('tank', 'Tank Top'),
        ('polo', 'Polo Shirt')
    ], string='Garment Type', help='Type of garment for printing')

    fabric_material = fields.Selection([
        ('cotton', '100% Cotton'),
        ('poly_cotton', 'Poly-Cotton Blend'),
        ('polyester', '100% Polyester'),
        ('triblend', 'Tri-Blend')
    ], string='Fabric Material', help='Material composition of the garment')

    is_printable = fields.Boolean(
        string='Printable',
        default=True,
        help='Whether this product can be custom printed'
    )

    print_area_width = fields.Float(
        string='Print Area Width (cm)',
        help='Maximum printable area width in centimeters'
    )

    print_area_height = fields.Float(
        string='Print Area Height (cm)',
        help='Maximum printable area height in centimeters'
    )