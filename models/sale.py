from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    requires_printing = fields.Boolean(
        string='Requires Printing',
        compute='_compute_requires_printing',
        store=True,
        help='Automatically set if any order line requires printing'
    )

    total_print_items = fields.Integer(
        string='Total Print Items',
        compute='_compute_total_print_items',
        store=True,
        help='Total number of items that need printing'
    )

    printing_status = fields.Selection([
        ('not_required', 'Printing Not Required'),
        ('pending', 'Printing Pending'),
        ('in_progress', 'Printing In Progress'),
        ('completed', 'Printing Completed')
    ], string='Printing Status', default='not_required', compute='_compute_printing_status', store=True)

    @api.depends('order_line.requires_printing')
    def _compute_requires_printing(self):
        """Compute if any line in the order requires printing"""
        for order in self:
            order.requires_printing = any(line.requires_printing for line in order.order_line)

    @api.depends('order_line.requires_printing', 'order_line.product_uom_qty')
    def _compute_total_print_items(self):
        """Compute total quantity of items that need printing"""
        for order in self:
            order.total_print_items = sum(
                line.product_uom_qty for line in order.order_line
                if line.requires_printing
            )

    @api.depends('order_line.printing_status')
    def _compute_printing_status(self):
        """Compute overall printing status based on line statuses"""
        for order in self:
            lines = order.order_line.filtered(lambda l: l.requires_printing)
            if not lines:
                order.printing_status = 'not_required'
            elif all(line.printing_status == 'completed' for line in lines):
                order.printing_status = 'completed'
            elif any(line.printing_status == 'in_progress' for line in lines):
                order.printing_status = 'in_progress'
            else:
                order.printing_status = 'pending'


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    requires_printing = fields.Boolean(
        string='Requires Printing',
        compute='_compute_requires_printing',
        store=True,
        help='Automatically determined based on product configuration'
    )

    design_attachment = fields.Binary(
        string='Design File',
        help='Upload design file for printing'
    )

    design_filename = fields.Char(
        string='Design Filename',
        help='Name of the uploaded design file'
    )

    printing_status = fields.Selection([
        ('pending', 'Pending'),
        ('approved', 'Design Approved'),
        ('in_progress', 'Printing In Progress'),
        ('completed', 'Printing Completed')
    ], string='Printing Status', default='pending')

    notes_for_printer = fields.Text(
        string='Notes for Printer',
        help='Special instructions for the printing team'
    )

    @api.depends('product_id')
    def _compute_requires_printing(self):
        """Compute if this line requires printing based on product"""
        for line in self:
            if line.product_id:
                line.requires_printing = (
                        line.product_id.is_printable and
                        line.product_id.garment_type in ['tshirt', 'hoodie', 'tank', 'polo']
                )
            else:
                line.requires_printing = False

    @api.onchange('product_id')
    def _onchange_product_id(self):
        """Reset printing-related fields when product changes"""
        if self.product_id:
            self.requires_printing = self.product_id.is_printable
            self.design_attachment = False
            self.design_filename = False
            self.printing_status = 'pending'
        else:
            self.requires_printing = False

    def action_approve_design(self):
        """Approve the design for printing"""
        for line in self:
            if not line.design_attachment:
                raise UserError("Please upload a design file before approval.")
            line.printing_status = 'approved'
        return True

    def action_start_printing(self):
        """Mark printing as in progress"""
        self.filtered(lambda l: l.printing_status == 'approved').write({
            'printing_status': 'in_progress'
        })

    def action_complete_printing(self):
        """Mark printing as completed"""
        self.filtered(lambda l: l.printing_status == 'in_progress').write({
            'printing_status': 'completed'
        })