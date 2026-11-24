{
    'name': 'FleetOne QueryOne Command Center Dataset',
    'version': '19.0.1.0.1',
    'license': 'LGPL-3',
    'depends': ['queryone', 'fleetone_dashboard', 'fleetone_reporting',
                'fleetone_vehicle', 'fleetone_driver', 'fleetone_repair',
                'fleetone_pm', 'fleetone_maintenance_history', 'fleetone_alerts'],
    'data': ['data/queries.xml'],
    'installable': True,
}
