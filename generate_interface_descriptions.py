import pandas as pd
import re

# Path to your Excel file
file_path = 'interface_spreadsheet.xlsx'

# Name of the sheets you want to load
sheet_list = ['LF-101', 'LF-102', 'SPN-201']

all_interfaces = []

for sheet in sheet_list:

    # Load the contents of the tab into a DataFrame
    df = pd.read_excel(file_path, sheet_name=sheet)
    # print(df)

    # Get the first cell value
    first_cell_value = df.iat[0, 0]
    #print(f"First cell value: {first_cell_value}")

    # Use regex to extract the Node ID from the first cell value
    search_node = re.search(r'(\d+)$', first_cell_value)
    if search_node:
        node_id = search_node.group(1)
        print(f"Switch Name: {sheet}")
        print(f"Extracted Node ID: {node_id}")
    else:
        print("No Node ID found in the first cell value.")

    # Determine if the switch is a leaf or spine from the first cell value
    if 'LF' in first_cell_value.upper():
        node_type = 'leaf'
    elif 'SPN' in first_cell_value.upper():
        node_type = 'spine'
    else:
        node_type = 'unknown'
    print(f"Node type: {node_type}")

    # Loop through the DataFrame rows to extract interface information
    switch_interfaces = []
    for index, row in df.iterrows():

        # Normalize interface names
        search_int = re.search(r'\d\/\d+', row['LOCAL INTERFACE'])
        if search_int:
            interface = search_int.group(0)
        else:
            interface = 'mgmt0'

        # Normalize connected device by removing single quotes
        if '\'' in str(row['CONNECTED DEVICE']):
            row['CONNECTED DEVICE'] = row['CONNECTED DEVICE'].replace('\'', '')
        
        # Normalize connected interface to handle NaN values
        if str(row['CONNECTED INTERFACE']) == 'nan':
            conn_int = ''
        else:
            conn_int = str(row['CONNECTED INTERFACE'])

        # Only gather info for non-MGMT interfaces and connected devices/interfaces
        if interface != 'mgmt0' and ('nan' not in str(row['CONNECTED DEVICE']) or conn_int != ''):
            interface_info = f"      - {{ node_id: {node_id}, node_type: {node_type}, interface: '{interface}', description: '{row['CONNECTED DEVICE']} - {conn_int}' }}"
            switch_interfaces.append(interface_info)
        else:
            continue
        
        all_interfaces.append(interface_info)

    for intf in switch_interfaces:
        print(intf)
    
    # Pause and ask for user input before proceeding to the next sheet
    input("Press Enter to continue to the next sheet...")

print("\nAll Interfaces Collected:")
for ansible_line in all_interfaces:
    print(ansible_line)
