{
    'name': 'FleetOne QueryOne AD04 Vehicle Detail Demo',
    'version': '19.0.3.2.0',
    'summary': 'Operational snapshot dataset for existing AD03 Unit, using official workflows',
    'author': 'PT Dua Empat Tujuh Open Source',
    'license': 'LGPL-3',
    'depends': ['queryone', 'fleetone_vehicle', 'fleetone_meter', 'fleetone_vehicle_360_access', 'fleetone_driver', 'fleetone_license_cert', 'fleetone_license', 'fleetone_payroll_time', 'fleetone_trip', 'fleetone_pm', 'fleetone_repair', 'fleetone_insurance', 'fleetone_fuel', 'fleetone_vendor', 'fleetone_violation'],
    'data': ['data/queryone_ad04.xml'],
    'installable': True,
    'auto_install': False,
    'application': False,
}
