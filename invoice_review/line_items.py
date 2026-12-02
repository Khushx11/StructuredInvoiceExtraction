"""Two table-reading strategies over shared OCR coordinates."""
from .geometry import field
from .headers import find_labels, label
from .normalise import normalise
from .schema import ITEM

HEADING = {
    "description": {"description", "item", "service", "product", "details"},
    "quantity": {"quantity", "qty", "units"},
    "unit_price": {"price", "rate", "unitprice"},
    "line_amount": {"amount", "extended", "extension", "linetotal"},
}


def columns(row, *, partial=False):
    found = {}
    for word in row:
        token = label(word.text)
        for name, aliases in HEADING.items():
            if token in aliases:
                found[name] = word.box[2]
    if set(found) == set(ITEM):
        return found
    # A partial table needs explicit headers on both sides of the row.
    if partial and {"description", "line_amount"} <= found.keys():
        if found["description"] < min(x for key, x in found.items() if key != "description"):
            return found
    return None


def is_footer(row):
    return (any(start == 0 and key in {"subtotal", "tax", "discount", "total"}
                for start, _, key in find_labels(row))
            or label(row[0].text) in {"payment", "terms", "notes", "page", "currency"})


def make_item(cells, page):
    return {key: field(words, page, normalise(key, " ".join(w.text for w in words)))
            for key, words in cells.items()}


def rules_row(row, page):
    if len(row) < 4 or any(normalise(key, word.text) is None for key, word in zip(ITEM[1:], row[-3:])):
        return None
    return make_item(dict(zip(ITEM, (row[:-3], [row[-3]], [row[-2]], [row[-1]]))), page)


def layout_row(row, page, anchors):
    cells = {key: [] for key in ITEM}
    numeric_columns = [key for key in ITEM[1:] if key in anchors]
    for word in row:
        key = min(numeric_columns, key=lambda name: abs(anchors[name] - word.box[2]))
        if abs(anchors[key] - word.box[2]) <= .067 and normalise(key, word.text) is not None:
            cells[key].append(word)
        else:
            cells["description"].append(word)
    if not cells["description"] or not any(cells[key] for key in ITEM[1:]):
        return None
    if len(anchors) < len(ITEM) and not cells["line_amount"]:
        return None
    return make_item(cells, page)


def extract(rows, page, layout, inherited):
    items = []
    used_partial_table = False
    anchors = inherited if layout else None
    for row in rows:
        if found := columns(row, partial=layout):
            anchors = found
        elif anchors and is_footer(row):
            anchors = None
        elif anchors:
            item = layout_row(row, page, anchors) if layout else rules_row(row, page)
            if item:
                items.append(item)
                used_partial_table |= len(anchors) < len(ITEM)
    return items, anchors, used_partial_table


