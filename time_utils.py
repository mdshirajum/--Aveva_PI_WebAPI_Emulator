import re
from datetime import datetime, timedelta, timezone

# Regex for parsing PI relative time (e.g., *, *-24h, *+10m)
PI_RELATIVE_TIME_REGEX = re.compile(r'^\*(?P<op>[+-])?(?:(?P<val>\d+)(?P<unit>s|m|h|d|w|mo|y))?$')

# Regex for parsing time intervals (e.g., 1h, 10m, 30s)
INTERVAL_REGEX = re.compile(r'^(?P<val>\d+)(?P<unit>s|m|h|d|w|mo|y)$')

def parse_duration(val_str, unit_str):
    val = int(val_str)
    if unit_str == 's':
        return timedelta(seconds=val)
    elif unit_str == 'm':
        return timedelta(minutes=val)
    elif unit_str == 'h':
        return timedelta(hours=val)
    elif unit_str == 'd':
        return timedelta(days=val)
    elif unit_str == 'w':
        return timedelta(weeks=val)
    elif unit_str == 'mo':
        return timedelta(days=val * 30)
    elif unit_str == 'y':
        return timedelta(days=val * 365)
    return timedelta()

def parse_pi_time(time_str):
    """
    Parses a PI time string (like '*', '*-24h', '*-1d', or a standard ISO format string)
    and returns a timezone-aware UTC datetime.
    """
    if not time_str:
        return datetime.now(timezone.utc)
    
    time_str = time_str.strip().lower()
    
    # Check for relative time
    match = PI_RELATIVE_TIME_REGEX.match(time_str)
    if match:
        now = datetime.now(timezone.utc)
        gd = match.groupdict()
        op = gd.get('op')
        val_str = gd.get('val')
        unit_str = gd.get('unit')
        
        if not op or not val_str or not unit_str:
            return now
            
        duration = parse_duration(val_str, unit_str)
        if op == '-':
            return now - duration
        else:
            return now + duration
            
    # Check for common ISO/Absolute time formats
    # Try ISO format
    try:
        dt = datetime.fromisoformat(time_str.replace('z', '+00:00'))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.convert_tz(timezone.utc) if dt.tzinfo != timezone.utc else dt
    except ValueError:
        pass
        
    # Try common formats
    formats = [
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(time_str, fmt)
            return dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
            
    # Fallback to now
    return datetime.now(timezone.utc)

def parse_interval(interval_str):
    """
    Parses an interval string (like '1h', '10m', '30s') and returns a timedelta.
    """
    if not interval_str:
        return timedelta(seconds=15)
    
    interval_str = interval_str.strip().lower()
    match = INTERVAL_REGEX.match(interval_str)
    if match:
        gd = match.groupdict()
        return parse_duration(gd.get('val'), gd.get('unit'))
    
    return timedelta(seconds=15)

def interpolate_data(start_time, end_time, interval, recorded_points):
    """
    Generates interpolated data points from start_time to end_time at each interval.
    recorded_points is a list of dicts: [{'timestamp': datetime, 'value': float, 'good': bool}]
    sorted by timestamp.
    """
    if not recorded_points:
        return []
        
    interpolated_points = []
    current_time = start_time
    
    while current_time <= end_time:
        # Find points before and after current_time
        before = None
        after = None
        
        # Binary search or simple iteration (recorded_points should be relatively small for typical API calls)
        for pt in recorded_points:
            pt_time = pt['timestamp']
            if pt_time <= current_time:
                if before is None or pt_time > before['timestamp']:
                    before = pt
            if pt_time >= current_time:
                if after is None or pt_time < after['timestamp']:
                    after = pt
                    break
        
        if before and after:
            t_diff = (after['timestamp'] - before['timestamp']).total_seconds()
            if t_diff == 0:
                val = before['value']
            else:
                ratio = (current_time - before['timestamp']).total_seconds() / t_diff
                val = before['value'] + (after['value'] - before['value']) * ratio
            good = before['good'] and after['good']
        elif before:
            val = before['value']
            good = before['good']
        elif after:
            val = after['value']
            good = after['good']
        else:
            val = 0.0
            good = False
            
        interpolated_points.append({
            'timestamp': current_time,
            'value': val,
            'good': good
        })
        
        current_time += interval
        
    return interpolated_points
