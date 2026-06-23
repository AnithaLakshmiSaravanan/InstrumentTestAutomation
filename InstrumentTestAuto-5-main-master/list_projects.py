#!/usr/bin/env python3
from campaign.jama_utils.cb_rest import Codebeamer
import sys
import json

try:
    cb = Codebeamer('https://retinatest.roche.com', 'Saravaa6', 'Umasaravanan1977', debug=False)
    projects = cb.ask_json('/cb/api/v3/projects')
    
    print('\nAvailable Projects:')
    if 'projectDtos' in projects:
        for p in projects['projectDtos']:
            print(f"  - {p.get('name')} (ID: {p.get('id')})")
    else:
        print(f"Response keys: {projects.keys() if isinstance(projects, dict) else 'Not a dict'}")
        
    # Save full response to file for inspection
    with open('projects_response.json', 'w') as f:
        json.dump(projects, f, indent=2)
    print("\nFull response saved to projects_response.json")
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
    sys.exit(1)

