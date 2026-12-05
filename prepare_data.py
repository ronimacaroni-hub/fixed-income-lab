"""Parse the retained official XML snapshot; no synthetic market observations."""
from pathlib import Path
import csv, json, hashlib
import xml.etree.ElementTree as ET
ROOT=Path(__file__).parent
raw=ROOT/'data/treasury_2024.xml'
ns={'m':'http://schemas.microsoft.com/ado/2007/08/dataservices/metadata','d':'http://schemas.microsoft.com/ado/2007/08/dataservices'}
tenors={'1MONTH':1/12,'2MONTH':2/12,'3MONTH':.25,'4MONTH':4/12,'6MONTH':.5,
        '1YEAR':1,'2YEAR':2,'3YEAR':3,'5YEAR':5,'7YEAR':7,'10YEAR':10,'20YEAR':20,'30YEAR':30}
rows=[]
for p in ET.parse(raw).findall('.//m:properties',ns):
    date=p.findtext('d:NEW_DATE',namespaces=ns)[:10]
    for name,years in tenors.items():
        value=p.findtext('d:BC_'+name,namespaces=ns)
        if value and value.strip(): rows.append((date,name,years,float(value)))
rows.sort(key=lambda r:(r[0],r[2]))
assert len({(r[0],r[1]) for r in rows})==len(rows)
assert rows and all(r[0].startswith('2024-') for r in rows)
with (ROOT/'data/treasury_2024.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['Date','Tenor','MaturityYears','YieldPct']);w.writerows(rows)
manifest={'source':'U.S. Treasury, daily par yield curve XML','url':'https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value=2024',
          'retrieved_date':'2026-12-05','first_date':rows[0][0],'last_date':rows[-1][0],
          'observations':len(rows),'dates':len({r[0] for r in rows}),'units':'annual yields in percent',
          'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'missing_values':'Omitted, never filled','type':'Historical par yields, not spot rates'}
(ROOT/'data/source.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
