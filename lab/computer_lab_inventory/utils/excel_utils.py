import openpyxl
import os
from datetime import datetime
import re

# ===== Device Excel Logic =====
DEVICE_EXCEL_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '../database/devices.xlsx'))
DEVICE_FIELDS = ["id", "name", "type", "brand", "serial_no", "purchase_date", "status"]

def get_all_devices():
    if not os.path.exists(DEVICE_EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.worksheets[0]
        ws.append(DEVICE_FIELDS)
        wb.save(DEVICE_EXCEL_FILE)
    wb = openpyxl.load_workbook(DEVICE_EXCEL_FILE)
    ws = wb.worksheets[0]
    devices = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] is not None:
            try:
                device = dict(zip(DEVICE_FIELDS, row))
                if device['id'] is not None and isinstance(device['id'], (int, str)) and str(device['id']).isdigit():
                    device['id'] = int(device['id'])
                devices.append(device)
            except Exception:
                continue
    return devices

def add_device(device):
    if not os.path.exists(DEVICE_EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.worksheets[0]
        ws.append(DEVICE_FIELDS)
        wb.save(DEVICE_EXCEL_FILE)
    wb = openpyxl.load_workbook(DEVICE_EXCEL_FILE)
    ws = wb.worksheets[0]
    ids = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] is not None and isinstance(row[0], (int, str)) and str(row[0]).isdigit():
            try:
                ids.append(int(row[0]))
            except Exception:
                continue
    new_id = max(ids) + 1 if ids else 1
    device_row = [new_id] + [device.get(field, "") for field in DEVICE_FIELDS[1:]]
    ws.append(device_row)
    wb.save(DEVICE_EXCEL_FILE)
    return new_id

def update_device(device_id, updated_device):
    wb = openpyxl.load_workbook(DEVICE_EXCEL_FILE)
    ws = wb.worksheets[0]
    for idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        cell = row[0]
        try:
            # Only convert to int if cell.value is int or digit string
            if isinstance(cell.value, int):
                row_id = cell.value
            elif isinstance(cell.value, str) and cell.value.isdigit():
                row_id = int(cell.value)
            else:
                continue
        except Exception:
            continue
        if row_id == int(device_id):
            for col, field in enumerate(DEVICE_FIELDS[1:], start=2):
                row[col-1].value = updated_device.get(field, row[col-1].value)
            wb.save(DEVICE_EXCEL_FILE)
            return True
    return False

def delete_device(device_id):
    wb = openpyxl.load_workbook(DEVICE_EXCEL_FILE)
    ws = wb.worksheets[0]
    for idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        cell = row[0]
        try:
            if isinstance(cell.value, int):
                row_id = cell.value
            elif isinstance(cell.value, str) and cell.value.isdigit():
                row_id = int(cell.value)
            else:
                continue
        except Exception:
            continue
        if row_id == int(device_id):
            ws.delete_rows(idx)
            wb.save(DEVICE_EXCEL_FILE)
            return True
    return False

# ===== Maintenance Excel Logic =====
MAINTENANCE_EXCEL_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '../database/maintenance.xlsx'))
MAINTENANCE_FIELDS = ["id", "device_id", "service_date", "details", "cost", "work_types", "technician", "priority", "status", "completion_date", "parts_replaced", "work_order_no", "estimated_duration", "actual_duration", "next_service_date", "notes", "created_by", "created_date", "updated_date"]

def get_all_maintenance():
    if not os.path.exists(MAINTENANCE_EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.worksheets[0]
        ws.append(MAINTENANCE_FIELDS)
        wb.save(MAINTENANCE_EXCEL_FILE)
    wb = openpyxl.load_workbook(MAINTENANCE_EXCEL_FILE)
    ws = wb.worksheets[0]
    records = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] is not None:
            try:
                # Pad the row with empty values if it's shorter than expected
                padded_row = list(row) + [""] * (len(MAINTENANCE_FIELDS) - len(row))
                record = dict(zip(MAINTENANCE_FIELDS, padded_row))
                if record['id'] is not None and isinstance(record['id'], (int, str)) and str(record['id']).isdigit():
                    record['id'] = int(record['id'])
                # Parse work_types if it's a string
                if record.get('work_types') and isinstance(record['work_types'], str):
                    try:
                        # Try to parse as JSON, fallback to comma-separated
                        import json
                        record['work_types'] = json.loads(record['work_types'])
                    except:
                        # Split by comma if JSON parsing fails
                        record['work_types'] = [wt.strip() for wt in record['work_types'].split(',') if wt.strip()]
                else:
                    record['work_types'] = []
                records.append(record)
            except Exception as e:
                print(f"Error parsing maintenance record: {e}")
                continue
    return records

def add_maintenance(record):
    if not os.path.exists(MAINTENANCE_EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.worksheets[0]
        ws.append(MAINTENANCE_FIELDS)
        wb.save(MAINTENANCE_EXCEL_FILE)
    
    wb = openpyxl.load_workbook(MAINTENANCE_EXCEL_FILE)
    ws = wb.worksheets[0]
    
    # Get existing IDs
    ids = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] is not None and isinstance(row[0], (int, str)) and str(row[0]).isdigit():
            try:
                ids.append(int(row[0]))
            except Exception:
                continue
    
    new_id = max(ids) + 1 if ids else 1
    
    # Prepare the record with all fields
    from datetime import datetime
    import json
    
    # Convert work_types list to JSON string
    work_types = record.get('work_types', [])
    if isinstance(work_types, list):
        work_types_str = json.dumps(work_types)
    else:
        work_types_str = str(work_types) if work_types else ""
    
    # Set default values for missing fields
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    record_data = {
        'id': new_id,
        'device_id': record.get('device_id', ''),
        'service_date': record.get('service_date', ''),
        'details': record.get('details', ''),
        'cost': record.get('cost', ''),
        'work_types': work_types_str,
        'technician': record.get('technician', ''),
        'priority': record.get('priority', 'Medium'),
        'status': record.get('status', 'completed'),
        'completion_date': record.get('completion_date', ''),
        'parts_replaced': record.get('parts_replaced', ''),
        'work_order_no': record.get('work_order_no', ''),
        'estimated_duration': record.get('estimated_duration', ''),
        'actual_duration': record.get('actual_duration', ''),
        'next_service_date': record.get('next_service_date', ''),
        'notes': record.get('notes', ''),
        'created_by': record.get('created_by', 'System'),
        'created_date': current_time,
        'updated_date': current_time
    }
    
    # Create row with all fields in correct order
    record_row = [record_data[field] for field in MAINTENANCE_FIELDS]
    ws.append(record_row)
    wb.save(MAINTENANCE_EXCEL_FILE)
    return new_id

def update_maintenance(maintenance_id, updated_data):
    """Update an existing maintenance record"""
    if not os.path.exists(MAINTENANCE_EXCEL_FILE):
        return False
    
    wb = openpyxl.load_workbook(MAINTENANCE_EXCEL_FILE)
    ws = wb.worksheets[0]
    
    for idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        cell = row[0]
        try:
            if isinstance(cell.value, int) and cell.value == maintenance_id:
                # Update the row with new data
                from datetime import datetime
                import json
                
                # Convert work_types list to JSON string if needed
                work_types = updated_data.get('work_types', [])
                if isinstance(work_types, list):
                    work_types_str = json.dumps(work_types)
                else:
                    work_types_str = str(work_types) if work_types else ""
                
                # Update the row
                updated_data['work_types'] = work_types_str
                updated_data['updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                for col_idx, field in enumerate(MAINTENANCE_FIELDS):
                    if field in updated_data:
                        ws.cell(row=idx, column=col_idx + 1, value=updated_data[field])
                
                wb.save(MAINTENANCE_EXCEL_FILE)
                return True
        except Exception:
            continue
    
    return False

def delete_maintenance(maintenance_id):
    """Delete a maintenance record"""
    if not os.path.exists(MAINTENANCE_EXCEL_FILE):
        return False
    
    wb = openpyxl.load_workbook(MAINTENANCE_EXCEL_FILE)
    ws = wb.worksheets[0]
    
    for idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        cell = row[0]
        try:
            if isinstance(cell.value, int) and cell.value == maintenance_id:
                ws.delete_rows(idx)
                wb.save(MAINTENANCE_EXCEL_FILE)
                return True
        except Exception:
            continue
    
    return False

# ===== Allocation Excel Logic =====
ALLOCATION_EXCEL_FILE = os.path.abspath(os.path.join(os.path.dirname(__file__), '../database/allocations.xlsx'))
ALLOCATION_FIELDS = ["id", "device_id", "lab_name", "allocated_date", "status"]

def get_all_allocations():
    if not os.path.exists(ALLOCATION_EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.worksheets[0]
        ws.append(ALLOCATION_FIELDS)
        wb.save(ALLOCATION_EXCEL_FILE)
    wb = openpyxl.load_workbook(ALLOCATION_EXCEL_FILE)
    ws = wb.worksheets[0]
    records = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] is not None:
            try:
                record = dict(zip(ALLOCATION_FIELDS, row))
                if record['id'] is not None and isinstance(record['id'], (int, str)) and str(record['id']).isdigit():
                    record['id'] = int(record['id'])
                records.append(record)
            except Exception:
                continue
    return records

def add_allocation(record):
    if not os.path.exists(ALLOCATION_EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.worksheets[0]
        ws.append(ALLOCATION_FIELDS)
        wb.save(ALLOCATION_EXCEL_FILE)
    wb = openpyxl.load_workbook(ALLOCATION_EXCEL_FILE)
    ws = wb.worksheets[0]
    ids = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] is not None and isinstance(row[0], (int, str)) and str(row[0]).isdigit():
            try:
                ids.append(int(row[0]))
            except Exception:
                continue
    new_id = max(ids) + 1 if ids else 1
    record_row = [new_id] + [record.get(field, "") for field in ALLOCATION_FIELDS[1:]]
    ws.append(record_row)
    wb.save(ALLOCATION_EXCEL_FILE)
    return new_id

def delete_allocation(allocation_id):
    wb = openpyxl.load_workbook(ALLOCATION_EXCEL_FILE)
    ws = wb.worksheets[0]
    for idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        cell = row[0]
        try:
            if isinstance(cell.value, int):
                row_id = cell.value
            elif isinstance(cell.value, str) and cell.value.isdigit():
                row_id = int(cell.value)
            else:
                continue
        except Exception:
            continue
        if row_id == int(allocation_id):
            ws.delete_rows(idx)
            wb.save(ALLOCATION_EXCEL_FILE)
            return True
    return False

def update_device_status(device_id, status):
    """Update device status when allocated/unallocated"""
    wb = openpyxl.load_workbook(DEVICE_EXCEL_FILE)
    ws = wb.worksheets[0]
    for idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
        cell = row[0]
        try:
            if isinstance(cell.value, int):
                row_id = cell.value
            elif isinstance(cell.value, str) and cell.value.isdigit():
                row_id = int(cell.value)
            else:
                continue
        except Exception:
            continue
        if row_id == int(device_id):
            # Update status column (6th column, index 5)
            row[5].value = status
            wb.save(DEVICE_EXCEL_FILE)
            return True
    return False 