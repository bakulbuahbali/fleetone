"""Fictional training catalogue. Values are not manufacturer approvals or prices."""
CATEGORIES = [
 ('POWERTRAIN','Powertrain'),('DRIVETRAIN','Drivetrain'),('ELECTRICAL','Electrical'),
 ('COOLING','Cooling'),('FUEL','Fuel System'),('BRAKE','Brake'),('STEERING','Steering'),
 ('SUSPENSION','Suspension'),('HYDRAULIC','Hydraulic'),('HVAC','HVAC'),
 ('TELEMATICS','Telematics'),('AUXILIARY','Body / Auxiliary')]
# key, name, category, attributes (name, number-or-text, unit), nominal IDR, own counters
RECIPES = [
 ('ENG','Engine Diesel 7.684 cc','POWERTRAIN',[('Fuel','Diesel',''),('Displacement',7684,'cc'),('Cylinders',6,'cylinder'),('Aspiration','Turbocharged',''),('Emission','Euro 4',''),('Rated Power',280,'PS')],180000000,False),
 ('TUR','Turbocharger Engine','POWERTRAIN',[('Application','Diesel engine',''),('Lubrication','Engine oil','')],18000000,False),
 ('TRN','Transmission Manual 6 Speed','DRIVETRAIN',[('Forward Gears',6,'gear'),('Control','Manual','')],65000000,False),
 ('DIF','Differential Rear Axle','DRIVETRAIN',[('Application','Rear drive axle',''),('Ratio','5.571 training reference','')],42000000,False),
 ('ALT','Alternator 24V 90A','ELECTRICAL',[('Voltage',24,'V'),('Current',90,'A')],4500000,False),
 ('STA','Starter Motor 24V','ELECTRICAL',[('Voltage',24,'V'),('Power',5,'kW')],3800000,False),
 ('BAT','Battery 12V 100Ah','ELECTRICAL',[('Voltage',12,'V'),('Capacity',100,'Ah'),('Cold Cranking',760,'CCA'),('Construction','Maintenance Free','')],2200000,False),
 ('ECU','Engine Control Unit','ELECTRICAL',[('Function','Engine Control',''),('Interface','CAN training reference','')],15500000,False),
 ('HYP','Hydraulic Pump Auxiliary','HYDRAULIC',[('Design','Variable displacement',''),('Application','Auxiliary hydraulic equipment','')],38000000,True),
 ('FAS','Fuel Assembly','FUEL',[('Fuel','Diesel',''),('Scope','Pump and injector subassembly','')],22000000,False),
 ('FUP','Fuel Pump','FUEL',[('Fuel','Diesel',''),('Application','Engine fuel delivery','')],8500000,False),
 ('INJ','Fuel Injector','FUEL',[('Fuel','Diesel',''),('Control','Electronic','')],4200000,False),
 ('CAS','Cooling Assembly','COOLING',[('Scope','Water pump and thermostat',''),('Coolant','OEM-compatible specification required','')],7800000,False),
 ('WAP','Water Pump','COOLING',[('Drive','Engine driven',''),('Function','Coolant circulation','')],3200000,False),
 ('THM','Thermostat','COOLING',[('Opening Temperature',82,'degC'),('Function','Temperature regulation','')],650000,False),
 ('ACP','Air Compressor Brake','BRAKE',[('Application','Compressed air brake',''),('Drive','Engine driven','')],9800000,False),
 ('GPS','Telematics Device','TELEMATICS',[('Supply',24,'V'),('Connectivity','Cellular / GNSS','')],2500000,False),
 ('ACC','Air Conditioning Compressor','HVAC',[('Function','Cabin cooling',''),('Refrigerant','Verify vehicle specification','')],4800000,False),
]
BRANDS=[('NUS','Nusantara Power Systems'),('PRM','Prima Electric Systems'),('HDA','Hydra Auxiliary Systems')]
LOCATIONS=[('WH-A','Gudang Komponen A','warehouse'),('WH-B','Gudang Komponen B','warehouse'),
 ('WS','Workshop Internal','workshop'),('VND','Vendor Overhaul Engine','vendor'),
 ('VND-E','Vendor Electrical Service','vendor'),('SCR','Area Karantina Scrap','scrap')]
EDGES=[('TUR','ENG'),('ALT','ENG'),('STA','ENG'),('FAS','ENG'),('FUP','FAS'),('INJ','FAS'),('CAS','ENG'),('WAP','CAS'),('THM','CAS')]
KEY='COMPONENT-OPERATIONS-2026-V1'
NOTE='Data latihan operasional FleetOne; nama penyedia/merek fiktif dan nilai teknis ilustratif. Bukan persetujuan teknis, invoice atau sertifikat pabrikan.'


