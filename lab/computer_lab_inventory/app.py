from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
from utils.excel_utils import get_all_devices, add_device, update_device, delete_device, get_all_maintenance, add_maintenance, get_all_allocations, add_allocation, delete_allocation, update_device_status
from datetime import datetime
import openpyxl

app = Flask(__name__)
app.secret_key = 'your_secret_key'
# Set up the correct database folder and path
base_dir = os.path.dirname(os.path.abspath(__file__))
db_folder = os.path.join(base_dir, 'database')
if not os.path.exists(db_folder):
    os.makedirs(db_folder)


USERS_EXCEL_FILE = os.path.join(db_folder, 'users.xlsx')
USER_FIELDS = ['username', 'password']

def add_user(username, password):
    if not os.path.exists(USERS_EXCEL_FILE):
        wb = openpyxl.Workbook()
        ws = wb.worksheets[0]
        ws.append(USER_FIELDS)
        wb.save(USERS_EXCEL_FILE)
    wb = openpyxl.load_workbook(USERS_EXCEL_FILE)
    ws = wb.worksheets[0]
    # Check for duplicate username
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row and row[0] == username:
            return False
    ws.append([username, password])
    wb.save(USERS_EXCEL_FILE)
    return True

# Routes
@app.route('/')
def home():
    return render_template('index.html')

# Login and logout removed; application runs without authentication

@app.route('/dashboard')
def dashboard():
    devices = get_all_devices()
    total_devices = len(devices)
    in_use = sum(1 for d in devices if d['status'] == 'in-use')
    available = sum(1 for d in devices if d['status'] == 'available')
    under_repair = sum(1 for d in devices if d['status'] == 'repair')
    return render_template(
        'dashboard.html',
        total_devices=total_devices,
        in_use=in_use,
        available=available,
        under_repair=under_repair
    )

@app.route('/allocations', methods=['GET', 'POST'])
def allocations():
    devices = get_all_devices()
    available_devices = [d for d in devices if d.get('status') == 'available']
    
    if request.method == 'POST':
        device_id = request.form['device_id']
        lab_name = request.form['lab_name'].strip()
        
        if not lab_name:
            flash('Lab name is required!', 'danger')
            return redirect(url_for('allocations'))
        
        # Check if device is available
        device = next((d for d in devices if str(d['id']) == str(device_id)), None)
        if not device or device.get('status') != 'available':
            flash('Selected device is not available for allocation!', 'danger')
            return redirect(url_for('allocations'))
        
        # Create allocation record
        allocation_data = {
            'device_id': device_id,
            'lab_name': lab_name,
            'allocated_date': datetime.now().strftime('%Y-%m-%d'),
            'status': 'active'
        }
        
        add_allocation(allocation_data)
        
        # Update device status to 'in-use'
        update_device_status(device_id, 'in-use')
        
        flash(f'Device {device["name"]} allocated to {lab_name} successfully!', 'success')
        return redirect(url_for('allocations'))
    
    # Get all allocations with device details
    allocations = get_all_allocations()
    device_dict = {str(d['id']): d for d in devices}
    
    for allocation in allocations:
        device = device_dict.get(str(allocation['device_id']))
        allocation['device'] = device if device else {'name': f'Device {allocation["device_id"]}'}
    
    return render_template('allocations.html', devices=available_devices, allocations=allocations)

@app.route('/allocation/unassign/<int:allocation_id>')
def unassign_device(allocation_id):
    allocations = get_all_allocations()
    allocation = next((a for a in allocations if a['id'] == allocation_id), None)
    
    if allocation:
        device_id = allocation['device_id']
        device = next((d for d in get_all_devices() if str(d['id']) == str(device_id)), None)
        
        if device:
            # Update device status back to 'available'
            update_device_status(device_id, 'available')
            
            # Delete allocation record
            delete_allocation(allocation_id)
            
            flash(f'Device {device["name"]} unassigned successfully!', 'success')
        else:
            flash('Device not found!', 'danger')
    else:
        flash('Allocation not found!', 'danger')
    
    return redirect(url_for('allocations'))

@app.route('/maintenance', methods=['GET', 'POST'])
def maintenance():
    devices = get_all_devices()
    edit_id = request.args.get('edit_id', type=int)
    edit_record = None
    
    # Get edit record if edit_id is provided
    if edit_id:
        maintenance_records = get_all_maintenance()
        for record in maintenance_records:
            if record['id'] == edit_id:
                edit_record = record
                break
    
    if request.method == 'POST':
        # Get all form data
        work_types = request.form.getlist('work_types[]')
        technician = request.form.get('technician', '').strip()
        priority = request.form.get('priority', 'Medium')
        edit_record_id = request.form.get('edit_id')
        
        # Create comprehensive maintenance record
        record = {
            'device_id': request.form['device_id'],
            'service_date': request.form['service_date'],
            'details': request.form['details'],
            'cost': request.form['cost'],
            'work_types': work_types,
            'technician': technician,
            'priority': priority,
            'status': 'completed',
            'completion_date': request.form['service_date'],  # Same as service date for completed work
            'parts_replaced': extract_parts_from_details(request.form['details']),
            'work_order_no': generate_work_order_number(),
            'estimated_duration': '',
            'actual_duration': '',
            'next_service_date': '',
            'notes': '',
            'created_by': 'System'
        }
        
        try:
            if edit_record_id:
                # Update existing record
                from utils.excel_utils import update_maintenance
                if update_maintenance(int(edit_record_id), record):
                    flash('Maintenance record updated successfully!', 'success')
                else:
                    flash('Error updating maintenance record!', 'error')
            else:
                # Add new record
                add_maintenance(record)
                flash('Maintenance record added successfully!', 'success')
        except Exception as e:
            flash(f'Error saving maintenance record: {str(e)}', 'error')
        
        return redirect(url_for('maintenance'))
    
    maintenance_records = get_all_maintenance()
    # Attach device name for display
    device_dict = {str(d['id']): d for d in devices}
    for r in maintenance_records:
        device = device_dict.get(str(r['device_id']))
        r['device'] = device if device else {'name': r['device_id']}
    
    return render_template('maintenance.html', devices=devices, maintenance_records=maintenance_records, edit_record=edit_record)

def extract_parts_from_details(details):
    """Extract parts information from maintenance details"""
    parts_keywords = ['RAM', 'hard disk', 'motherboard', 'processor', 'power supply', 'fan', 'cable']
    extracted_parts = []
    
    details_lower = details.lower()
    for part in parts_keywords:
        if part in details_lower:
            extracted_parts.append(part.title())
    
    return ', '.join(extracted_parts) if extracted_parts else ''

def generate_work_order_number():
    """Generate a unique work order number"""
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    return f"WO-{timestamp}"



@app.route('/maintenance/delete/<int:maintenance_id>', methods=['POST'])
def delete_maintenance(maintenance_id):
    """Delete a maintenance record"""
    from utils.excel_utils import delete_maintenance
    
    try:
        if delete_maintenance(maintenance_id):
            flash('Maintenance record deleted successfully!', 'success')
        else:
            flash('Error deleting maintenance record!', 'error')
    except Exception as e:
        flash(f'Error deleting maintenance record: {str(e)}', 'error')
    
    return redirect(url_for('maintenance'))

@app.route('/reports')
def reports():
    search = request.args.get('search', '')
    devices = get_all_devices()
    
    # Filter devices based on search
    if search:
        search_lower = search.lower()
        devices = [d for d in devices if 
                  search_lower in d.get('name', '').lower() or
                  search_lower in d.get('type', '').lower() or
                  search_lower in d.get('brand', '').lower()]
    
    return render_template('report.html', devices=devices)

@app.route('/export/excel')
def export_excel():
    devices = get_all_devices()
    # Create Excel file
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Device Report"
    
    # Add headers
    headers = ['ID', 'Name', 'Type', 'Brand', 'Serial No', 'Purchase Date', 'Status']
    ws.append(headers)
    
    # Add data
    for device in devices:
        ws.append([
            device.get('id', ''),
            device.get('name', ''),
            device.get('type', ''),
            device.get('brand', ''),
            device.get('serial_no', ''),
            device.get('purchase_date', ''),
            device.get('status', '')
        ])
    
    # Save to temporary file
    import tempfile
    import os
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx')
    wb.save(temp_file.name)
    temp_file.close()
    
    from flask import send_file
    return send_file(temp_file.name, as_attachment=True, download_name='device_report.xlsx')

@app.route('/export/pdf')
def export_pdf():
    # For now, redirect to reports page with a message
    flash('PDF export feature coming soon!', 'info')
    return redirect(url_for('reports'))

@app.route('/manage_devices', methods=['GET', 'POST'])
def manage_devices():
    edit_id = request.args.get('edit_id', type=int)
    edit_device = None
    devices = get_all_devices()
    if edit_id:
        for d in devices:
            if d['id'] == edit_id:
                edit_device = d
                break
    if request.method == 'POST':
        name = request.form['name'].strip()
        type_ = request.form['type'].strip()
        brand = request.form['brand'].strip()
        serial_no = request.form['serial_no'].strip()
        purchase_date = request.form['purchase_date'].strip()
        status = request.form['status'].strip()
        error = None
        if not (name and type_ and brand and serial_no and purchase_date and status):
            error = 'All fields are required.'
        elif not serial_no.isdigit():
            error = 'Serial Number must be a number.'
        try:
            datetime.strptime(purchase_date, "%Y-%m-%d")
        except ValueError:
            error = 'Purchase Date must be a valid date (YYYY-MM-DD).'
        if error:
            flash(error, 'danger')
            return render_template('manage_devices.html', devices=devices, edit_device=edit_device)
        device_data = {
            'name': name,
            'type': type_,
            'brand': brand,
            'serial_no': serial_no,
            'purchase_date': purchase_date,
            'status': status
        }
        if edit_device:
            update_device(edit_id, device_data)
            flash('Device updated successfully!', 'success')
        else:
            add_device(device_data)
            flash('Device added successfully!', 'success')
        return redirect(url_for('manage_devices'))
    return render_template('manage_devices.html', devices=devices, edit_device=edit_device)

@app.route('/delete_device/<int:device_id>')
def delete_device_route(device_id):
    delete_device(device_id)
    flash('Device deleted successfully!')
    return redirect(url_for('manage_devices'))

@app.route('/register', methods=['POST'])
def register():
    username = request.form['new_username']
    password = request.form['new_password']
    if not username or not password:
        flash('Username and password are required.', 'danger')
        return redirect(url_for('home'))
    if add_user(username, password):
        flash('User created successfully! You can now log in.', 'success')
    else:
        flash('Username already exists. Please choose another.', 'danger')
    return redirect(url_for('home'))

if __name__ == '__main__':
    if not os.path.exists('database'):
        os.makedirs('database')
    app.run(debug=True) 