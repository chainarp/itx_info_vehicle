# -*- coding: utf-8 -*-
{
    'name': 'ITX Info Vehicle',
    'version': '19.0.2.2.0',
    'category': 'Inventory/Inventory',
    'summary': 'Vehicle Information Management for Salvage Car Parts',
    'description': """
ITX Info Vehicle - Salvage Car Parts Management
================================================

Manage vehicle information hierarchy for salvage car parts business:
- Brand → Model → Generation → Spec (4-level hierarchy)
- Master Data: Body Types, Engines, Part Templates, BOM Templates
- Part Categories (hierarchical)
- Auto-generate Internal Reference
- Product integration with vehicle compatibility

Features:
- Vehicle hierarchy management (Brand/Model/Generation/Spec)
- Support Minor Change (Pre-MC/Post-MC) as separate Generation records
- Body Type and Engine master tables
- Part Templates - Standardized part names (master table)
- BOM Templates - Standard parts per body type
- Hierarchical part categories
- Auto-generate Internal Reference from abbreviations
- Extend product.template with vehicle part fields
- Compatible Specs (Many2many) for cross-compatibility
- Part Brand and Part Number fields
- Python-based UK constraint (only for vehicle parts)

Developed by IT Expert Training & Outsourcing Co. (Thailand)
    """,
    'author': 'IT Expert Training & Outsourcing Co.',
    'website': 'https://www.itexpert.co.th',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'product',
        'stock',
        'sale',
        'purchase',
        'stock_dropshipping',
    ],
    'data': [
        # Security
        'security/ir.model.access.csv',
        # Data
        'data/ir_sequence_data.xml',
        'data/part_category_data.xml',
        'data/product_attribute_data.xml',
        'data/part_origin_data.xml',
        'data/part_condition_data.xml',
        'data/vehicle_brand_data.xml',
        'data/vehicle_model_data.xml',
        'data/vehicle_generation_data.xml',
        'data/mgr_body_type_data.xml',
        'data/mgr_engine_data.xml',
        'data/vehicle_spec_data.xml',
        # Demo Specs from Excel body types (educated guesses)
        'data/demo_specs_from_excel.xml',
        # Part Templates (~80 records from user Excel)
        'data/template_part_data.xml',
        # BOM Templates (7 body types x ~56 parts each)
        'data/template_bom_data.xml',
        # Demo contacts (insurance, garages, parts dealers)
        'data/demo_contacts_data.xml',
        # Demo Vehicle Parts - DISABLED (needs itx_part_name_id)
        # 'data/demo_vehicle_parts.xml',
        # Views
        'views/mgr_body_type_views.xml',
        'views/mgr_engine_views.xml',
        'views/vehicle_brand_views.xml',
        'views/vehicle_model_views.xml',
        'views/vehicle_generation_views.xml',
        'views/vehicle_spec_views.xml',
        'views/part_category_views.xml',
        'views/part_origin_views.xml',
        'views/part_condition_views.xml',
        'views/template_part_views.xml',
        'views/template_bom_views.xml',
        'views/product_template_views.xml',
        'views/menuitems.xml',
    ],
    'demo': [],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
}
