import unittest
import json
from datetime import datetime, timezone
import app
import data_store
import time_utils

class TestPIWebAPISimulator(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Initialize DB and populate dummy history
        data_store.init_db()
        data_store.pre_populate_history()
        # Create Flask test client
        cls.client = app.app.test_client()

    def test_root_landing(self):
        resp = self.client.get('/piwebapi')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Links', data)
        self.assertIn('DataServers', data['Links'])
        self.assertIn('AssetServers', data['Links'])

    def test_dataservers(self):
        resp = self.client.get('/piwebapi/dataservers')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        self.assertEqual(len(data['Items']), 1)
        self.assertEqual(data['Items'][0]['Name'], 'PIServer1')

    def test_dataserver_points(self):
        resp = self.client.get('/piwebapi/dataservers/dataserver_id/points')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        self.assertGreater(len(data['Items']), 0)
        self.assertEqual(data['Items'][0]['Name'], 'Houston.B-210.Temperature')


    def test_assetservers(self):
        resp = self.client.get('/piwebapi/assetservers')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        self.assertEqual(len(data['Items']), 1)
        self.assertEqual(data['Items'][0]['Name'], 'AFServer1')

    def test_databases(self):
        resp = self.client.get('/piwebapi/assetservers/assetserver_id/databases')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        self.assertEqual(data['Items'][0]['Name'], 'NuGreen')

    def test_root_elements(self):
        resp = self.client.get('/piwebapi/databases/db_nugreen/elements')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        names = [item['Name'] for item in data['Items']]
        self.assertIn('Houston', names)
        self.assertIn('Oakland', names)

    def test_element_navigation(self):
        # Get child of Houston (should be Cracking Process)
        resp = self.client.get('/piwebapi/elements/E_Houston/elements')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data['Items'][0]['Name'], 'Cracking Process')
        
        # Get child of Cracking Process (should be Equipment)
        resp2 = self.client.get('/piwebapi/elements/E_Houston_Cracking/elements')
        self.assertEqual(resp2.status_code, 200)
        data2 = resp2.get_json()
        self.assertEqual(data2['Items'][0]['Name'], 'Equipment')

        # Get equipment child elements (should be B-210, C-110, E-100)
        resp3 = self.client.get('/piwebapi/elements/E_Houston_Equipment/elements')
        self.assertEqual(resp3.status_code, 200)
        data3 = resp3.get_json()
        names = [item['Name'] for item in data3['Items']]
        self.assertIn('B-210', names)
        self.assertIn('C-110', names)
        self.assertIn('E-100', names)

    def test_element_attributes(self):
        # Boiler B-210 attributes
        resp = self.client.get('/piwebapi/elements/E_Houston_B-210/attributes')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(len(data['Items']), 3)
        names = [item['Name'] for item in data['Items']]
        self.assertIn('Temperature', names)
        self.assertIn('Pressure', names)
        self.assertIn('Steam Flow', names)

    def test_selected_fields(self):
        # Query with selectedFields
        resp = self.client.get('/piwebapi/elements/E_Houston_B-210/attributes?selectedFields=Items.WebId;Items.Name')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        for item in data['Items']:
            self.assertIn('WebId', item)
            self.assertIn('Name', item)
            self.assertNotIn('Path', item)
            self.assertNotIn('Links', item)

    def test_stream_value(self):
        # Attribute stream value
        resp = self.client.get('/piwebapi/streams/A_Houston_B-210_Temperature/value')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Timestamp', data)
        self.assertIn('Value', data)
        self.assertTrue(data['Good'])
        self.assertEqual(data['UnitsAbbreviation'], '°C')

    def test_stream_recorded(self):
        # Get recorded history
        resp = self.client.get('/piwebapi/streams/A_Houston_B-210_Pressure/recorded?startTime=*-30m&endTime=*')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        self.assertGreater(len(data['Items']), 0)
        for item in data['Items']:
            self.assertIn('Timestamp', item)
            self.assertIn('Value', item)

    def test_stream_interpolated(self):
        # Get interpolated values at 5-minute intervals
        resp = self.client.get('/piwebapi/streams/A_Houston_B-210_Temperature/interpolated?startTime=*-15m&endTime=*&interval=5m')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        # Should be exactly 4 points: -15m, -10m, -5m, now
        self.assertEqual(len(data['Items']), 4)

    def test_streamsets_value(self):
        resp = self.client.get('/piwebapi/streamsets/value?webId=A_Houston_B-210_Temperature&webId=A_Houston_B-210_Pressure')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('Items', data)
        self.assertEqual(len(data['Items']), 2)
        webids = [item['WebId'] for item in data['Items']]
        self.assertIn('A_Houston_B-210_Temperature', webids)
        self.assertIn('A_Houston_B-210_Pressure', webids)

    def test_batch_processing(self):
        # Test batch request with parent substitution
        batch_body = {
            "GetElement": {
                "Method": "GET",
                "Resource": "/piwebapi/elements/E_Houston_B-210"
            },
            "GetAttrs": {
                "Method": "GET",
                "Resource": "/piwebapi/elements/{0}/attributes",
                "ParentIds": ["GetElement"],
                "Parameters": ["$.GetElement.Content.WebId"]
            },
            "GetTempVal": {
                "Method": "GET",
                "Resource": "/piwebapi/streams/{0}/value",
                "ParentIds": ["GetAttrs"],
                "Parameters": ["$.GetAttrs.Content.Items[0].WebId"]
            }
        }
        
        resp = self.client.post('/piwebapi/batch', json=batch_body)
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        
        self.assertIn('GetElement', data)
        self.assertEqual(data['GetElement']['Status'], 200)
        self.assertEqual(data['GetElement']['Content']['Name'], 'B-210')
        
        self.assertIn('GetAttrs', data)
        self.assertEqual(data['GetAttrs']['Status'], 200)
        self.assertEqual(len(data['GetAttrs']['Content']['Items']), 3)
        self.assertEqual(data['GetAttrs']['Content']['Items'][0]['Name'], 'Temperature')
        
        self.assertIn('GetTempVal', data)
        self.assertEqual(data['GetTempVal']['Status'], 200)
        self.assertIn('Value', data['GetTempVal']['Content'])

if __name__ == '__main__':
    unittest.main()
