import json
data = json.load(open('test_list.json'))
print('Total tests:', len(data))
print('\nFirst 10 tests:')
for i, d in enumerate(data[:10]):
    proj = d.get('tr_project_id', 'N/A')
    if isinstance(proj, str) and len(proj) > 50:
        proj = proj[:50] + '...'
    print(f"Test {i}: tr_api_id={d.get('tr_api_id')}, tc_id={d.get('tc_project_id')}")
