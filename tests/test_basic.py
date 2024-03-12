import json
from src.statusboard import as_table, to_json, ProbeResult

def test_json_roundtrip():
    results = [ProbeResult("A","u",True,200,12.3), ProbeResult("B","u",False,None,None,"err")]
    data = json.loads(to_json(results))
    assert isinstance(data, list)
    assert data[0]["ok"] is True
    assert data[1]["ok"] is False


def test_table_formatting():
    results = [ProbeResult("Svc","u",True,200,10.0)]
    table = as_table(results)
    assert "Svc" in table and "UP" in table and "200" in table
