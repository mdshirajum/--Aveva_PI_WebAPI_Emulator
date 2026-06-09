import os
import urllib.parse
from flask import Flask, jsonify, request, make_response, redirect
import data_store
import time_utils
import hierarchy

app = Flask(__name__)

# Basic Auth checking (any credentials allowed, but we parse it to simulate Auth)
def check_auth():
    auth = request.authorization
    if auth:
        # User provided authentication (Basic Auth)
        # We accept it and print for debugging
        print(f"Authenticated request from user: {auth.username}")
    return True

@app.before_request
def before_request_func():
    check_auth()

@app.route('/', methods=['GET'])
def index():
    return redirect('/piwebapi')

def make_link(path):
    """
    Returns an absolute URL based on the current request host.
    """
    base = request.host_url.rstrip('/')
    return base + path

# Field filtering helper
def apply_selected_fields(data, selected_fields_str):
    if not selected_fields_str:
        return data
        
    fields = [f.strip() for f in selected_fields_str.split(';') if f.strip()]
    if not fields:
        return data
        
    if isinstance(data, dict):
        # If it's a list response
        if 'Items' in data and isinstance(data['Items'], list):
            items_fields = []
            other_fields = []
            for f in fields:
                if f.lower().startswith('items.'):
                    items_fields.append(f.split('.', 1)[1])
                else:
                    other_fields.append(f)
            
            filtered_data = {}
            if other_fields:
                for f in other_fields:
                    if f in data:
                        filtered_data[f] = data[f]
            else:
                filtered_data = {k: v for k, v in data.items() if k != 'Items'}
                
            filtered_items = []
            for item in data['Items']:
                if isinstance(item, dict) and items_fields:
                    filt_item = {k: item[k] for k in items_fields if k in item}
                    filtered_items.append(filt_item)
                else:
                    filtered_items.append(item)
            filtered_data['Items'] = filtered_items
            return filtered_data
        else:
            # Single item dictionary
            return {k: data[k] for k in fields if k in data}
            
    return data

@app.route('/piwebapi', methods=['GET'])
def root():
    resp = {
        'Links': {
            'Self': make_link('/piwebapi'),
            'DataServers': make_link('/piwebapi/dataservers'),
            'AssetServers': make_link('/piwebapi/assetservers')
        }
    }
    return jsonify(resp)

@app.route('/piwebapi/dataservers', methods=['GET'])
def list_dataservers():
    items = []
    for ds in hierarchy.DATASERVERS:
        items.append({
            'WebId': ds['WebId'],
            'Name': ds['Name'],
            'Path': ds['Path'],
            'IsConnected': ds['IsConnected'],
            'ServerVersion': ds['ServerVersion'],
            'Links': {k: make_link(v) for k, v in ds['Links'].items()}
        })
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/dataservers/<webid>/points', methods=['GET'])
def list_dataserver_points(webid):
    if webid != 'dataserver_id':
        return jsonify({'Error': 'Data Server not found'}), 404
        
    pts = hierarchy.get_points()
    items = []
    for pt in pts:
        items.append({
            'WebId': pt['WebId'],
            'Name': pt['Name'],
            'Path': pt['Path'],
            'Descriptor': pt['Descriptor'],
            'PointClass': pt['PointClass'],
            'PointType': pt['PointType'],
            'DigitalSetName': pt['DigitalSetName'],
            'EngineeringUnits': pt['EngineeringUnits'],
            'Step': pt['Step'],
            'Future': pt['Future'],
            'Links': {k: make_link(v) for k, v in pt['Links'].items()}
        })
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))


@app.route('/piwebapi/assetservers', methods=['GET'])
def list_assetservers():
    items = []
    for ass in hierarchy.ASSETSERVERS:
        items.append({
            'WebId': ass['WebId'],
            'Name': ass['Name'],
            'Path': ass['Path'],
            'IsConnected': ass['IsConnected'],
            'ServerVersion': ass['ServerVersion'],
            'Links': {k: make_link(v) for k, v in ass['Links'].items()}
        })
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/assetservers/<webid>/databases', methods=['GET'])
def list_databases(webid):
    if webid != 'assetserver_id':
        return jsonify({'Error': 'Asset Server not found'}), 404
        
    items = []
    for db in hierarchy.DATABASES:
        items.append({
            'WebId': db['WebId'],
            'Name': db['Name'],
            'Path': db['Path'],
            'Description': db['Description'],
            'Links': {k: make_link(v) for k, v in db['Links'].items()}
        })
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/databases/<webid>', methods=['GET'])
def get_database(webid):
    db_match = None
    for db in hierarchy.DATABASES:
        if db['WebId'] == webid:
            db_match = db
            break
            
    if not db_match:
        return jsonify({'Error': 'Database not found'}), 404
        
    res = {
        'WebId': db_match['WebId'],
        'Name': db_match['Name'],
        'Path': db_match['Path'],
        'Description': db_match['Description'],
        'Links': {k: make_link(v) for k, v in db_match['Links'].items()}
    }
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/databases/<webid>/elements', methods=['GET'])
def list_root_elements(webid):
    if webid != 'db_nugreen':
        return jsonify({'Error': 'Database not found'}), 404
        
    # Root elements of NuGreen are Houston and Oakland
    items = []
    for el_webid in ['E_Houston', 'E_Oakland']:
        el = hierarchy.ELEMENTS[el_webid]
        items.append(format_element_response(el))
        
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/elements/<webid>', methods=['GET'])
def get_element(webid):
    el = hierarchy.ELEMENTS.get(webid)
    if not el:
        return jsonify({'Error': 'Element not found'}), 404
        
    res = format_element_response(el)
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/elements/<webid>/elements', methods=['GET'])
def list_child_elements(webid):
    el = hierarchy.ELEMENTS.get(webid)
    if not el:
        return jsonify({'Error': 'Element not found'}), 404
        
    items = []
    for child_webid in el.get('ChildWebIds', []):
        child = hierarchy.ELEMENTS.get(child_webid)
        if child:
            items.append(format_element_response(child))
            
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/elements/<webid>/attributes', methods=['GET'])
def list_element_attributes(webid):
    el = hierarchy.ELEMENTS.get(webid)
    if not el:
        return jsonify({'Error': 'Element not found'}), 404
        
    items = []
    for attr in el.get('Attributes', []):
        items.append(format_attribute_response(attr, webid))
        
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/attributes/<webid>', methods=['GET'])
def get_attribute(webid):
    attr = hierarchy.ATTRIBUTES_BY_WEBID.get(webid)
    if not attr:
        return jsonify({'Error': 'Attribute not found'}), 404
        
    res = format_attribute_response(attr, attr['ElementWebId'])
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/points/<webid>', methods=['GET'])
def get_point(webid):
    pt = hierarchy.get_point_by_webid(webid)
    if not pt:
        return jsonify({'Error': 'Point not found'}), 404
        
    res = {
        'WebId': pt['WebId'],
        'Name': pt['Name'],
        'Path': pt['Path'],
        'Descriptor': pt['Descriptor'],
        'PointClass': pt['PointClass'],
        'PointType': pt['PointType'],
        'DigitalSetName': pt['DigitalSetName'],
        'EngineeringUnits': pt['EngineeringUnits'],
        'Step': pt['Step'],
        'Future': pt['Future'],
        'Links': {k: make_link(v) for k, v in pt['Links'].items()}
    }
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

# --- Streams Endpoints (Value, Recorded, Interpolated) ---

@app.route('/piwebapi/streams/<webid>/value', methods=['GET'])
def get_stream_value(webid):
    tag_name, uom = resolve_stream_tag(webid)
    if not tag_name:
        return jsonify({'Error': 'Stream not found'}), 404
        
    pt = data_store.get_current_value(tag_name)
    res = format_data_point(pt, uom)
    return jsonify(res)

@app.route('/piwebapi/streams/<webid>/recorded', methods=['GET'])
def get_stream_recorded(webid):
    tag_name, uom = resolve_stream_tag(webid)
    if not tag_name:
        return jsonify({'Error': 'Stream not found'}), 404
        
    start_str = request.args.get('startTime', '*-1d')
    end_str = request.args.get('endTime', '*')
    
    start_dt = time_utils.parse_pi_time(start_str)
    end_dt = time_utils.parse_pi_time(end_str)
    
    points = data_store.get_recorded_values(tag_name, start_dt, end_dt)
    
    # Format results
    items = [format_data_point(pt, uom) for pt in points]
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/streams/<webid>/interpolated', methods=['GET'])
def get_stream_interpolated(webid):
    tag_name, uom = resolve_stream_tag(webid)
    if not tag_name:
        return jsonify({'Error': 'Stream not found'}), 404
        
    start_str = request.args.get('startTime', '*-1d')
    end_str = request.args.get('endTime', '*')
    interval_str = request.args.get('interval', '1h')
    
    start_dt = time_utils.parse_pi_time(start_str)
    end_dt = time_utils.parse_pi_time(end_str)
    interval_td = time_utils.parse_interval(interval_str)
    
    # Query database including surrounding boundaries for interpolation accuracy
    recorded_points = data_store.get_recorded_values(tag_name, start_dt, end_dt)
    
    # Interpolate
    interpolated = time_utils.interpolate_data(start_dt, end_dt, interval_td, recorded_points)
    
    items = [format_data_point(pt, uom) for pt in interpolated]
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

# --- Streamsets Endpoints ---

@app.route('/piwebapi/streamsets/value', methods=['GET'])
def get_streamsets_value():
    webids = request.args.getlist('webId')
    items = []
    for wid in webids:
        tag_name, uom = resolve_stream_tag(wid)
        if tag_name:
            pt = data_store.get_current_value(tag_name)
            items.append({
                'WebId': wid,
                'Name': tag_name.split('.')[-1],
                'Value': format_data_point(pt, uom)
            })
            
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

@app.route('/piwebapi/streamsets/recorded', methods=['GET'])
def get_streamsets_recorded():
    webids = request.args.getlist('webId')
    start_str = request.args.get('startTime', '*-1d')
    end_str = request.args.get('endTime', '*')
    
    start_dt = time_utils.parse_pi_time(start_str)
    end_dt = time_utils.parse_pi_time(end_str)
    
    items = []
    for wid in webids:
        tag_name, uom = resolve_stream_tag(wid)
        if tag_name:
            points = data_store.get_recorded_values(tag_name, start_dt, end_dt)
            items.append({
                'WebId': wid,
                'Name': tag_name.split('.')[-1],
                'Items': [format_data_point(pt, uom) for pt in points]
            })
            
    res = {'Items': items}
    return jsonify(apply_selected_fields(res, request.args.get('selectedFields')))

# --- Batch execution controller ---

@app.route('/piwebapi/batch', methods=['POST'])
def batch():
    batch_req = request.get_json(force=True)
    if not batch_req:
        return jsonify({"Error": "Invalid batch request body"}), 400
        
    results = {}
    completed = set()
    uncompleted = list(batch_req.keys())
    
    client = app.test_client()
    
    while uncompleted:
        progress = False
        for key in list(uncompleted):
            req_info = batch_req[key]
            parent_ids = req_info.get('ParentIds', [])
            
            # Check if all parents are completed
            if all(p in completed for p in parent_ids):
                # Resolve parameters
                params_exprs = req_info.get('Parameters', [])
                resolved_params = []
                for expr in params_exprs:
                    val = evaluate_jsonpath(results, expr)
                    resolved_params.append(val if val is not None else '')
                    
                # Format Resource URL
                resource = req_info.get('Resource', '')
                for idx, val in enumerate(resolved_params):
                    resource = resource.replace(f"{{{idx}}}", str(val))
                    
                # Parse Resource URL to get relative path and query parameters
                parsed_url = urllib.parse.urlparse(resource)
                path = parsed_url.path
                if not path.startswith('/piwebapi'):
                    if path.startswith('$/'):
                        path = '/piwebapi/' + path[2:]
                    elif not path.startswith('/'):
                        path = '/piwebapi/' + path
                        
                query_string = parsed_url.query
                
                # Execute the simulated subrequest
                method = req_info.get('Method', 'GET').upper()
                content = req_info.get('Content')
                headers = req_info.get('Headers', {})
                
                if 'Authorization' in request.headers and 'Authorization' not in headers:
                    headers['Authorization'] = request.headers['Authorization']
                
                # Run subrequest locally
                resp = client.open(
                    path,
                    method=method,
                    query_string=query_string,
                    headers=headers,
                    json=content
                )
                
                resp_content = None
                if resp.data:
                    try:
                        resp_content = resp.get_json()
                    except Exception:
                        resp_content = resp.data.decode('utf-8')
                        
                results[key] = {
                    "Status": resp.status_code,
                    "Headers": {k: v for k, v in resp.headers.items()},
                    "Content": resp_content
                }
                
                completed.add(key)
                uncompleted.remove(key)
                progress = True
                break
                
        if not progress:
            return jsonify({
                "Error": "Unresolvable dependency in batch request. Check ParentIds."
            }), 400
            
    return jsonify(results)

# --- Helper Formatting Functions ---

def format_element_response(el):
    return {
        'WebId': el['WebId'],
        'Name': el['Name'],
        'TemplateName': el['TemplateName'],
        'Path': el['Path'],
        'HasChildren': el['HasChildren'],
        'Links': {
            'Self': make_link(f"/piwebapi/elements/{el['WebId']}"),
            'Elements': make_link(f"/piwebapi/elements/{el['WebId']}/elements"),
            'Attributes': make_link(f"/piwebapi/elements/{el['WebId']}/attributes"),
            'Database': make_link('/piwebapi/databases/db_nugreen')
        }
    }

def format_attribute_response(attr, element_webid):
    wid = attr['WebId']
    pt_webid = hierarchy.make_webid_for_point(attr['Tag'])
    return {
        'WebId': wid,
        'Name': attr['Name'],
        'Path': attr['Path'],
        'Type': attr['Type'],
        'HasChildren': False,
        'Links': {
            'Self': make_link(f"/piwebapi/attributes/{wid}"),
            'Value': make_link(f"/piwebapi/streams/{wid}/value"),
            'Recorded': make_link(f"/piwebapi/streams/{wid}/recorded"),
            'Interpolated': make_link(f"/piwebapi/streams/{wid}/interpolated"),
            'Point': make_link(f"/piwebapi/points/{pt_webid}"),
            'Element': make_link(f"/piwebapi/elements/{element_webid}")
        }
    }

def format_data_point(pt, uom=None):
    ts_str = pt['timestamp'].strftime("%Y-%m-%dT%H:%M:%SZ")
    res = {
        "Timestamp": ts_str,
        "Value": pt['value'],
        "Good": pt['good'],
        "Questionable": False,
        "Substituted": False
    }
    if uom:
        res["UnitsAbbreviation"] = uom
    return res

def resolve_stream_tag(webid):
    """
    Checks if the stream webid refers to an AF Attribute or a PI Point.
    Returns (tag_name, uom) or (None, None).
    """
    # 1. Check if it's an attribute
    attr = hierarchy.ATTRIBUTES_BY_WEBID.get(webid)
    if attr:
        return attr['Tag'], attr['UOM']
        
    # 2. Check if it's a point
    tag = hierarchy.parse_point_webid(webid)
    if tag:
        # Find UOM if possible
        for a in hierarchy.ATTRIBUTES_BY_WEBID.values():
            if a['Tag'] == tag:
                return tag, a['UOM']
        return tag, None
        
    return None, None

def evaluate_jsonpath(data, path_str):
    parts = path_str.split('.')
    if parts[0] == '$':
        parts = parts[1:]
        
    curr = data
    for part in parts:
        if '[' in part and part.endswith(']'):
            name, index_str = part.split('[', 1)
            index = int(index_str[:-1])
            if name:
                if isinstance(curr, dict):
                    curr = curr.get(name)
                else:
                    return None
            if isinstance(curr, list) and index < len(curr):
                curr = curr[index]
            else:
                return None
        else:
            if isinstance(curr, dict):
                curr = curr.get(part)
            else:
                return None
    return curr

if __name__ == '__main__':
    # Initialize DB & pre-populate history
    data_store.pre_populate_history()
    
    # Start generator thread
    data_store.start_generator_thread()
    
    # Start flask app
    app.run(host='0.0.0.0', port=5000, debug=False)
