"""Fixed starter catalogue. Values are training examples, not OEM approvals."""
CATEGORIES = [
    ('HT', 'Heavy Truck'), ('BUS', 'Bus'), ('TR', 'Trailer'), ('LT', 'Light Truck'),
    ('PC', 'Passenger Car'), ('OTR', 'Off-Road / OTR'), ('IND', 'Forklift / Industrial'),
    ('MC', 'Motorcycle'), ('AG', 'Agricultural'),
]
BRANDS = ['Bridgestone', 'Michelin', 'Goodyear', 'Continental', 'Dunlop', 'Hankook', 'Giti', 'Sailun']
# Category, application, size, section width, ratio, rim, construction, tube type.
SPECS = [
    ('HT','drive','315/80 R22.5',315,80,22.5,'radial','tubeless'),
    ('HT','drive','295/80 R22.5',295,80,22.5,'radial','tubeless'),
    ('HT','drive','11R22.5',0,0,22.5,'radial','tubeless'),
    ('HT','steer','315/80 R22.5',315,80,22.5,'radial','tubeless'),
    ('HT','steer','295/80 R22.5',295,80,22.5,'radial','tubeless'),
    ('HT','steer','11R22.5',0,0,22.5,'radial','tubeless'),
    ('HT','all_position','295/75 R22.5',295,75,22.5,'radial','tubeless'),
    ('HT','all_position','12R22.5',0,0,22.5,'radial','tubeless'),
    ('BUS','steer','275/70 R22.5',275,70,22.5,'radial','tubeless'),
    ('BUS','drive','275/70 R22.5',275,70,22.5,'radial','tubeless'),
    ('BUS','all_position','295/80 R22.5',295,80,22.5,'radial','tubeless'),
    ('BUS','all_position','11R22.5',0,0,22.5,'radial','tubeless'),
    ('TR','trailer','385/65 R22.5',385,65,22.5,'radial','tubeless'),
    ('TR','trailer','385/55 R22.5',385,55,22.5,'radial','tubeless'),
    ('TR','trailer','425/65 R22.5',425,65,22.5,'radial','tubeless'),
    ('TR','trailer','11R22.5',0,0,22.5,'radial','tubeless'),
    ('LT','all_position','225/75 R16',225,75,16,'radial','tubeless'),
    ('LT','all_position','235/85 R16',235,85,16,'radial','tubeless'),
    ('LT','all_position','245/75 R16',245,75,16,'radial','tubeless'),
    ('LT','all_position','265/70 R16',265,70,16,'radial','tubeless'),
    ('PC','all_position','185/65 R15',185,65,15,'radial','tubeless'),
    ('PC','all_position','195/65 R15',195,65,15,'radial','tubeless'),
    ('PC','all_position','205/55 R16',205,55,16,'radial','tubeless'),
    ('PC','all_position','215/60 R16',215,60,16,'radial','tubeless'),
    ('OTR','other','23.5R25',0,0,25,'radial','tubeless'),
    ('OTR','other','20.5R25',0,0,25,'radial','tubeless'),
    ('OTR','other','26.5R25',0,0,25,'radial','tubeless'),
    ('IND','other','7.00-12',0,0,12,'bias','tube'),
    ('IND','other','8.25-15',0,0,15,'bias','tube'),
    ('IND','other','6.50-10 Solid',0,0,10,'solid','solid'),
    ('MC','other','90/90-17',90,90,17,'bias','tube'),
    ('MC','other','100/80-17',100,80,17,'bias','tubeless'),
    ('MC','other','110/70-17',110,70,17,'bias','tubeless'),
    ('AG','other','18.4-30',0,0,30,'bias','tube'),
    ('AG','other','16.9-28',0,0,28,'bias','tube'),
    ('AG','other','12.4-24',0,0,24,'bias','tube'),
]
APPLICATIONS = {'drive':'Drive Axle Tire', 'steer':'Steer Axle Tire', 'trailer':'Trailer Tire',
                'all_position':'All Position Tire', 'other':'Special Application Tire'}
PROFILES = {
    'HT': (18,4,100000,1.0,True), 'BUS':(16,4,90000,0.9,True),
    'TR':(16,4,100000,1.1,True), 'LT':(12,3,60000,0.35,False),
    'PC':(8,2,50000,0.18,False), 'OTR':(30,8,30000,3.5,True),
    'IND':(16,4,20000,0.4,False), 'MC':(6,2,20000,0.08,False),
    'AG':(30,8,25000,0.7,False),
}


def product_recipe(index):
    cat, application, size, width, ratio, rim, construction, tube = SPECS[index-1]
    brand = BRANDS[(index-1) % len(BRANDS)]
    pattern = 'Regional ' + APPLICATIONS[application].replace(' Tire','') + ' P%02d' % index
    if index == 1:
        brand, pattern = 'Bridgestone', 'M729'
    elif index == 2:
        brand, pattern = 'Michelin', 'X Multi D'
    return dict(index=index, category=cat, application=application, size=size, width=width,
                ratio=ratio, rim=rim, construction=construction, tube=tube,
                brand=brand, pattern=pattern, profile=PROFILES[cat])
