import json
from types import SimpleNamespace
from invoice_review.geometry import Word
from invoice_review.extract import extract
from invoice_review.review import change, display, start
from invoice_review.export import export

record = None

def handle(payload):
    global record
    data = json.loads(payload)
    try:
        if "pages" in data:
            pages = [SimpleNamespace(number=p["number"], engine=p["engine"],
                     words=[Word(**w) for w in p["words"]]) for p in data["pages"]]
            if not any(p.words for p in pages):
                raise ValueError("No text detected. Try a clearer page.")
            record = start(extract(pages, data["method"]), .8, filename=data["name"],
                           digest=data["digest"], pages=data["pages"], auto_approval=False)
        else:
            if data["revision"] != record["revision"]:
                raise ValueError("The record changed. Review your edit and retry.")
            record = change(record, data)
        exports = {k: export(record,k) for k in ("json","csv")} if record["status"]=="approved" else {}
        return json.dumps({"document": display(record), "exports": exports}, allow_nan=False)
    except ValueError as exc:
        return json.dumps({"error": str(exc)})
