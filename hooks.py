# -*- coding: utf-8 -*-

import logging

_logger = logging.getLogger(__name__)


def post_init_hook(env):
    """Create demo product.template + dynamic variants for sample specs.

    Runs once at module install. Creates product templates for each
    (spec, part_template) from BOM template master data, then generates
    one variant per template using default origin × condition.
    """
    _logger.info("itx_info_vehicle: Creating demo product templates + variants...")

    TemplateBom = env['itx.info.vehicle.template.bom']
    ProductTemplate = env['product.template']
    Spec = env['itx.info.vehicle.spec']

    demo_spec_xmlids = [
        'itx_info_vehicle.spec_vigo_g2_30g_dcab',
        'itx_info_vehicle.spec_vigo_g2_25e_dcab',
    ]

    specs = env['ir.model.data']
    demo_specs = Spec
    for xmlid in demo_spec_xmlids:
        try:
            demo_specs |= env.ref(xmlid)
        except ValueError:
            pass

    if not demo_specs:
        _logger.warning("No demo specs found, skipping product creation.")
        return

    default_origin = env['itx.info.vehicle.part.origin'].search(
        [('is_default', '=', True)], limit=1,
    )
    default_condition = env['itx.info.vehicle.part.condition'].search(
        [('is_default', '=', True)], limit=1,
    )

    if not default_origin or not default_condition:
        _logger.warning("No default origin/condition found, skipping.")
        return

    created_templates = 0
    created_variants = 0

    for spec in demo_specs:
        if not spec.body_type_id:
            continue

        bom_lines = TemplateBom.search([
            ('body_type_id', '=', spec.body_type_id.id),
        ])

        for bom_line in bom_lines:
            part_tmpl = bom_line.part_template_id
            if not part_tmpl:
                continue

            domain = [
                ('itx_is_vehicle_part', '=', True),
                ('itx_spec_id', '=', spec.id),
                ('itx_part_name_id', '=', part_tmpl.id),
            ]
            existing = ProductTemplate.search(domain, limit=1)
            if existing:
                continue

            tmpl = ProductTemplate.create({
                'name': part_tmpl.name,
                'itx_is_vehicle_part': True,
                'itx_spec_id': spec.id,
                'itx_part_name_id': part_tmpl.id,
                'itx_part_category_id': part_tmpl.category_id.id if part_tmpl.category_id else False,
                'type': 'consu',
                'is_storable': True,
                'tracking': 'lot',
                'sale_ok': True,
                'purchase_ok': False,
                'list_price': 0.0,
            })
            created_templates += 1

            origin = bom_line.default_part_origin_id or default_origin
            condition = bom_line.default_part_condition_id or default_condition

            try:
                variant = tmpl._get_or_create_variant(origin, condition)
                if variant:
                    created_variants += 1
            except Exception as e:
                _logger.warning(
                    "Failed to create variant for %s / %s: %s",
                    spec.code, part_tmpl.name, e,
                )

    _logger.info(
        "itx_info_vehicle: Created %d templates, %d variants.",
        created_templates, created_variants,
    )
