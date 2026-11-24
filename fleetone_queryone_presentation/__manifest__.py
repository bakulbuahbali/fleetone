{
    'name': 'FleetOne QueryOne Presentation',
    'version': '19.0.1.0.1',
    'summary': 'Source-backed reminder presentation recipes executed by QueryOne',
    'license': 'LGPL-3',
    'depends': ['queryone', 'fleetone_alertone_bridge', 'fleetone_fluid',
                'fleetone_pm', 'fleetone_trip', 'fleetone_insurance',
                'fleetone_vendor', 'fleetone_tool_inventory', 'fleetone_tire', 'fleetone_contract',
                'fleetone_compliance', 'fleetone_payroll_time', 'fleetone_tracker'],
    'data': ['data/queries.xml'],
    'installable': True,
    'application': False,
}
