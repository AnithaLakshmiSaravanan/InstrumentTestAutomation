#!/usr/bin/env python3
from campaign.jama_utils.cb_rest import Codebeamer
import json

try:
    cb = Codebeamer('https://retinatest.roche.com', 'Saravaa6', 'Umasaravanan1977', debug=False)
    
    # Get the test run fields to see what's available
    test_run_id = 9451509
    fields = cb.get_test_run_fields(test_run_id)
    
    # Get editable field definition map
    field_map = cb.get_editable_field_definition_map(test_run_id)
    
    print('\nEditable Fields Available on Test Run 9451509:')
    print('=' * 80)
    for field_name, field_def in field_map.items():
        print(f"Field Name: {field_name}")
        print(f"  Field ID: {field_def['fieldId']}")
        print(f"  Type: {field_def['type']}")
        print()
    
    # Save to file
    with open('editable_fields.json', 'w') as f:
        json.dump(field_map, f, indent=2)
    print("\nFull field definitions saved to editable_fields.json")
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
