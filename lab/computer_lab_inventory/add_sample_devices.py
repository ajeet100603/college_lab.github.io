#!/usr/bin/env python3
"""
Script to add sample devices with the new device types
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.excel_utils import add_device

def add_sample_devices():
    """Add sample devices to demonstrate the new device types"""
    
    sample_devices = [
        # Display & Input Devices
        {
            'name': 'Dell 24" LED Monitor',
            'type': 'Monitor (LED/LCD)',
            'brand': 'Dell',
            'serial_no': '1001',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'HP USB Keyboard',
            'type': 'Keyboard (USB)',
            'brand': 'HP',
            'serial_no': '1002',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Logitech USB Mouse',
            'type': 'Mouse (USB)',
            'brand': 'Logitech',
            'serial_no': '1003',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'VGA Cable 2m',
            'type': 'VGA Cable',
            'brand': 'Generic',
            'serial_no': '1004',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'HDMI Cable 3m',
            'type': 'HDMI Cable',
            'brand': 'Amazon Basics',
            'serial_no': '1005',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        
        # Power & Connection
        {
            'name': 'Monitor Power Cable',
            'type': 'Power Cable (Monitor)',
            'brand': 'Generic',
            'serial_no': '1006',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'CPU Power Cable',
            'type': 'Power Cable (CPU)',
            'brand': 'Generic',
            'serial_no': '1007',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': '3-Pin Power Cord',
            'type': '3-Pin Power Cord',
            'brand': 'Generic',
            'serial_no': '1008',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'APC UPS 1000VA',
            'type': 'UPS',
            'brand': 'APC',
            'serial_no': '1009',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Extension Board 6-Port',
            'type': 'Extension Board',
            'brand': 'Generic',
            'serial_no': '1010',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        
        # Networking & Internet
        {
            'name': 'Cat6 LAN Cable 10m',
            'type': 'LAN Cable (Ethernet)',
            'brand': 'Cable Matters',
            'serial_no': '1011',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'RJ-45 Connector Pack',
            'type': 'RJ-45 Connector',
            'brand': 'Generic',
            'serial_no': '1012',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'TP-Link Wi-Fi Router',
            'type': 'Wi-Fi Router',
            'brand': 'TP-Link',
            'serial_no': '1013',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Cisco Network Switch 8-Port',
            'type': 'Network Switch',
            'brand': 'Cisco',
            'serial_no': '1014',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        
        # Data Storage
        {
            'name': 'Kingston USB 32GB',
            'type': 'USB Pendrive',
            'brand': 'Kingston',
            'serial_no': '1015',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Seagate External HDD 1TB',
            'type': 'External Hard Drive',
            'brand': 'Seagate',
            'serial_no': '1016',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        
        # Maintenance Tools
        {
            'name': 'Screwdriver Set 10-Piece',
            'type': 'Screwdriver Set',
            'brand': 'Generic',
            'serial_no': '1017',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Air Blower Can',
            'type': 'Air Blower',
            'brand': 'Generic',
            'serial_no': '1018',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        
        # Audio/Video Accessories
        {
            'name': 'Creative Speakers 2.1',
            'type': 'Speakers',
            'brand': 'Creative',
            'serial_no': '1019',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Projector VGA Cable 5m',
            'type': 'Projector Cable (VGA)',
            'brand': 'Generic',
            'serial_no': '1020',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Projector HDMI Cable 5m',
            'type': 'Projector Cable (HDMI)',
            'brand': 'Amazon Basics',
            'serial_no': '1021',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        
        # Computer Components
        {
            'name': 'Intel Core i5 Processor',
            'type': 'CPU',
            'brand': 'Intel',
            'serial_no': '1022',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Corsair RAM 8GB DDR4',
            'type': 'RAM',
            'brand': 'Corsair',
            'serial_no': '1023',
            'purchase_date': '2024-01-15',
            'status': 'available'
        },
        {
            'name': 'Western Digital HDD 500GB',
            'type': 'Hard Disk',
            'brand': 'Western Digital',
            'serial_no': '1024',
            'purchase_date': '2024-01-15',
            'status': 'available'
        }
    ]
    
    print("Adding sample devices...")
    print("=" * 50)
    
    for i, device in enumerate(sample_devices, 1):
        try:
            device_id = add_device(device)
            print(f"✓ Added: {device['name']} (ID: {device_id})")
        except Exception as e:
            print(f"✗ Failed to add {device['name']}: {e}")
    
    print("\n" + "=" * 50)
    print("Sample devices added successfully!")
    print(f"Total devices added: {len(sample_devices)}")

if __name__ == "__main__":
    add_sample_devices()
