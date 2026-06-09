import urllib.parse

DATASERVERS = [
    {
        'WebId': 'dataserver_id',
        'Name': 'PIServer1',
        'Path': '\\\\PIServer1',
        'IsConnected': True,
        'ServerVersion': '1.8.6.1',
        'Links': {
            'Self': '/piwebapi/dataservers/dataserver_id',
            'Points': '/piwebapi/dataservers/dataserver_id/points'
        }
    }
]

ASSETSERVERS = [
    {
        'WebId': 'assetserver_id',
        'Name': 'AFServer1',
        'Path': '\\\\AFServer1',
        'IsConnected': True,
        'ServerVersion': '2.10.5.9000',
        'Links': {
            'Self': '/piwebapi/assetservers/assetserver_id',
            'Databases': '/piwebapi/assetservers/assetserver_id/databases'
        }
    }
]

DATABASES = [
    {
        'WebId': 'db_nugreen',
        'Name': 'NuGreen',
        'Path': '\\\\AFServer1\\NuGreen',
        'Description': 'NuGreen Sample Database',
        'Links': {
            'Self': '/piwebapi/databases/db_nugreen',
            'Elements': '/piwebapi/databases/db_nugreen/elements',
            'AssetServer': '/piwebapi/assetservers/assetserver_id'
        }
    }
]

# In NuGreen, the hierarchy is:
# NuGreen (DB) -> Houston / Oakland (Sites)
#   Houston -> Cracking Process (Area)
#     Cracking Process -> Equipment (Folder)
#       Equipment -> B-210 (Boiler)
#       Equipment -> C-110 (Compressor)
#       Equipment -> E-100 (Heat Exchanger)
#   Oakland -> Cracking Process (Area)
#     Cracking Process -> Equipment (Folder)
#       Equipment -> B-220 (Boiler)
#       Equipment -> C-120 (Compressor)
#       Equipment -> E-110 (Heat Exchanger)

ELEMENTS = {
    'E_Houston': {
        'WebId': 'E_Houston',
        'Name': 'Houston',
        'TemplateName': 'Site',
        'Path': '\\\\AFServer1\\NuGreen\\Houston',
        'ParentWebId': None,
        'HasChildren': True,
        'ChildWebIds': ['E_Houston_Cracking']
    },
    'E_Houston_Cracking': {
        'WebId': 'E_Houston_Cracking',
        'Name': 'Cracking Process',
        'TemplateName': 'Area',
        'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process',
        'ParentWebId': 'E_Houston',
        'HasChildren': True,
        'ChildWebIds': ['E_Houston_Equipment']
    },
    'E_Houston_Equipment': {
        'WebId': 'E_Houston_Equipment',
        'Name': 'Equipment',
        'TemplateName': '',
        'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment',
        'ParentWebId': 'E_Houston_Cracking',
        'HasChildren': True,
        'ChildWebIds': ['E_Houston_B-210', 'E_Houston_C-110', 'E_Houston_E-100']
    },
    'E_Houston_B-210': {
        'WebId': 'E_Houston_B-210',
        'Name': 'B-210',
        'TemplateName': 'Boiler',
        'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\B-210',
        'ParentWebId': 'E_Houston_Equipment',
        'HasChildren': False,
        'ChildWebIds': [],
        'Attributes': [
            {
                'WebId': 'A_Houston_B-210_Temperature',
                'Name': 'Temperature',
                'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\B-210|Temperature',
                'Type': 'Double',
                'Tag': 'Houston.B-210.Temperature',
                'UOM': '°C'
            },
            {
                'WebId': 'A_Houston_B-210_Pressure',
                'Name': 'Pressure',
                'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\B-210|Pressure',
                'Type': 'Double',
                'Tag': 'Houston.B-210.Pressure',
                'UOM': 'psi'
            },
            {
                'WebId': 'A_Houston_B-210_SteamFlow',
                'Name': 'Steam Flow',
                'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\B-210|Steam Flow',
                'Type': 'Double',
                'Tag': 'Houston.B-210.SteamFlow',
                'UOM': 'lb/hr'
            }
        ]
    },
    'E_Houston_C-110': {
        'WebId': 'E_Houston_C-110',
        'Name': 'C-110',
        'TemplateName': 'Compressor',
        'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\C-110',
        'ParentWebId': 'E_Houston_Equipment',
        'HasChildren': False,
        'ChildWebIds': [],
        'Attributes': [
            {
                'WebId': 'A_Houston_C-110_RPM',
                'Name': 'RPM',
                'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\C-110|RPM',
                'Type': 'Double',
                'Tag': 'Houston.C-110.RPM',
                'UOM': 'rpm'
            },
            {
                'WebId': 'A_Houston_C-110_Vibration',
                'Name': 'Vibration',
                'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\C-110|Vibration',
                'Type': 'Double',
                'Tag': 'Houston.C-110.Vibration',
                'UOM': 'mil'
            }
        ]
    },
    'E_Houston_E-100': {
        'WebId': 'E_Houston_E-100',
        'Name': 'E-100',
        'TemplateName': 'Heat Exchanger',
        'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\E-100',
        'ParentWebId': 'E_Houston_Equipment',
        'HasChildren': False,
        'ChildWebIds': [],
        'Attributes': [
            {
                'WebId': 'A_Houston_E-100_InletTemp',
                'Name': 'Inlet Temp',
                'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\E-100|Inlet Temp',
                'Type': 'Double',
                'Tag': 'Houston.E-100.InletTemp',
                'UOM': '°C'
            },
            {
                'WebId': 'A_Houston_E-100_OutletTemp',
                'Name': 'Outlet Temp',
                'Path': '\\\\AFServer1\\NuGreen\\Houston\\Cracking Process\\Equipment\\E-100|Outlet Temp',
                'Type': 'Double',
                'Tag': 'Houston.E-100.OutletTemp',
                'UOM': '°C'
            }
        ]
    },
    
    'E_Oakland': {
        'WebId': 'E_Oakland',
        'Name': 'Oakland',
        'TemplateName': 'Site',
        'Path': '\\\\AFServer1\\NuGreen\\Oakland',
        'ParentWebId': None,
        'HasChildren': True,
        'ChildWebIds': ['E_Oakland_Cracking']
    },
    'E_Oakland_Cracking': {
        'WebId': 'E_Oakland_Cracking',
        'Name': 'Cracking Process',
        'TemplateName': 'Area',
        'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process',
        'ParentWebId': 'E_Oakland',
        'HasChildren': True,
        'ChildWebIds': ['E_Oakland_Equipment']
    },
    'E_Oakland_Equipment': {
        'WebId': 'E_Oakland_Equipment',
        'Name': 'Equipment',
        'TemplateName': '',
        'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment',
        'ParentWebId': 'E_Oakland_Cracking',
        'HasChildren': True,
        'ChildWebIds': ['E_Oakland_B-220', 'E_Oakland_C-120', 'E_Oakland_E-110']
    },
    'E_Oakland_B-220': {
        'WebId': 'E_Oakland_B-220',
        'Name': 'B-220',
        'TemplateName': 'Boiler',
        'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\B-220',
        'ParentWebId': 'E_Oakland_Equipment',
        'HasChildren': False,
        'ChildWebIds': [],
        'Attributes': [
            {
                'WebId': 'A_Oakland_B-220_Temperature',
                'Name': 'Temperature',
                'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\B-220|Temperature',
                'Type': 'Double',
                'Tag': 'Oakland.B-220.Temperature',
                'UOM': '°C'
            },
            {
                'WebId': 'A_Oakland_B-220_Pressure',
                'Name': 'Pressure',
                'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\B-220|Pressure',
                'Type': 'Double',
                'Tag': 'Oakland.B-220.Pressure',
                'UOM': 'psi'
            },
            {
                'WebId': 'A_Oakland_B-220_SteamFlow',
                'Name': 'Steam Flow',
                'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\B-220|Steam Flow',
                'Type': 'Double',
                'Tag': 'Oakland.B-220.SteamFlow',
                'UOM': 'lb/hr'
            }
        ]
    },
    'E_Oakland_C-120': {
        'WebId': 'E_Oakland_C-120',
        'Name': 'C-120',
        'TemplateName': 'Compressor',
        'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\C-120',
        'ParentWebId': 'E_Oakland_Equipment',
        'HasChildren': False,
        'ChildWebIds': [],
        'Attributes': [
            {
                'WebId': 'A_Oakland_C-120_RPM',
                'Name': 'RPM',
                'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\C-120|RPM',
                'Type': 'Double',
                'Tag': 'Oakland.C-120.RPM',
                'UOM': 'rpm'
            },
            {
                'WebId': 'A_Oakland_C-120_Vibration',
                'Name': 'Vibration',
                'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\C-120|Vibration',
                'Type': 'Double',
                'Tag': 'Oakland.C-120.Vibration',
                'UOM': 'mil'
            }
        ]
    },
    'E_Oakland_E-110': {
        'WebId': 'E_Oakland_E-110',
        'Name': 'E-110',
        'TemplateName': 'Heat Exchanger',
        'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\E-110',
        'ParentWebId': 'E_Oakland_Equipment',
        'HasChildren': False,
        'ChildWebIds': [],
        'Attributes': [
            {
                'WebId': 'A_Oakland_E-110_InletTemp',
                'Name': 'Inlet Temp',
                'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\E-110|Inlet Temp',
                'Type': 'Double',
                'Tag': 'Oakland.E-110.InletTemp',
                'UOM': '°C'
            },
            {
                'WebId': 'A_Oakland_E-110_OutletTemp',
                'Name': 'Outlet Temp',
                'Path': '\\\\AFServer1\\NuGreen\\Oakland\\Cracking Process\\Equipment\\E-110|Outlet Temp',
                'Type': 'Double',
                'Tag': 'Oakland.E-110.OutletTemp',
                'UOM': '°C'
            }
        ]
    }
}

# Create simple lookups
ATTRIBUTES_BY_WEBID = {}
for el_webid, el in ELEMENTS.items():
    for attr in el.get('Attributes', []):
        ATTRIBUTES_BY_WEBID[attr['WebId']] = {
            'WebId': attr['WebId'],
            'Name': attr['Name'],
            'Path': attr['Path'],
            'Type': attr['Type'],
            'Tag': attr['Tag'],
            'UOM': attr['UOM'],
            'ElementWebId': el_webid
        }

def make_webid_for_point(tag_name):
    # WebId representation of a PI point
    safe_tag = urllib.parse.quote_plus(tag_name)
    return f"pt_{safe_tag}"

def parse_point_webid(point_webid):
    if point_webid.startswith("pt_"):
        return urllib.parse.unquote_plus(point_webid[3:])
    return None

def get_points():
    points = []
    for el_webid, el in ELEMENTS.items():
        for attr in el.get('Attributes', []):
            tag = attr['Tag']
            pt_webid = make_webid_for_point(tag)
            points.append({
                'WebId': pt_webid,
                'Name': tag,
                'Path': f"\\\\PIServer1\\{tag}",
                'Descriptor': f"Simulated tag for {attr['Path']}",
                'PointClass': 'classic',
                'PointType': 'Float32',
                'DigitalSetName': '',
                'EngineeringUnits': attr['UOM'],
                'Step': False,
                'Future': False,
                'Links': {
                    'Self': f'/piwebapi/points/{pt_webid}',
                    'Value': f'/piwebapi/streams/{pt_webid}/value',
                    'Recorded': f'/piwebapi/streams/{pt_webid}/recorded',
                    'Interpolated': f'/piwebapi/streams/{pt_webid}/interpolated'
                }
            })
    return points

def get_point_by_webid(pt_webid):
    tag = parse_point_webid(pt_webid)
    if not tag:
        return None
    for p in get_points():
        if p['WebId'] == pt_webid:
            return p
    return None
