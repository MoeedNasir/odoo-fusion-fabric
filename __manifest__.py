# -*- coding: utf-8 -*-
{
    'name': 'Fusion Fabric Core',
    'version': '1.0.0',
    'summary': "Core module for Fusion Fabric T-shirt business",
    'description': """
        Core functionality for Fusion Fabric custom T-shirt business.
        Handles product extensions, sales workflows, and manufacturing integration.
    """,
    'category': 'Manufacturing',
    'author': 'Moeed Nasir',
    'license': 'LGPL-3',
    'depends': ['base', 'sale', 'stock', 'mrp', 'website'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_views.xml',
        'views/sale_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
