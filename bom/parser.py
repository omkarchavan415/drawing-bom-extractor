"""Detect header bands and reconstruct rows using their positions on the sheet."""
import re
from bisect import bisect_right
from statistics import median


def center(word):
    return (word[1] + word[3]) / 2


def label(text):
    token = re.sub(r"[^a-z]", "", text.lower())
    for field, names in {
        "item": ("item", "find", "pos", "sno", "no", "position"),
        "quantity": ("qty", "quantity", "qnty"),
        "description": ("description", "designation", "nomenclature", "nomenciature", "name"),
        "part_number": ("part", "article", "drawing", "drg", "dag", "ident"),
        "material": ("material", "matl", "specification"),
        "remarks": ("remarks", "remark"), "unit": ("unit",),
        "level": ("lvl", "level"), "weight": ("weight",), "size": ("size",)
    }.items():
        if token in names:
            return field
    return None


def headers(words):
    quantities = [w for w in words if label(w[4]) == "quantity"]
    for qty in quantities:
        height = max(4, qty[3]-qty[1])
        band = sorted((w for w in words if abs(center(w)-center(qty)) < height*.6), key=lambda w:w[0])
        # Split simultaneous tables at large gaps or repeated quantity headings.
        groups = [[]]
        for w in band:
            if groups[-1] and w[0]-groups[-1][-1][2] > height*26:
                groups.append([])
            groups[-1].append(w)
        group = next(g for g in groups if qty in g)
        qindices = [i for i,w in enumerate(group) if label(w[4])=="quantity"]
        qi = group.index(qty)
        # Repeated tables with quantity first (or an item immediately before quantity).
        starts = [i-1 if i and group[i-1][4].upper()=="ITEM" else i for i in qindices]
        idx = qindices.index(qi)
        group = group[starts[idx] if idx else 0:starts[idx+1] if idx+1<len(starts) else len(group)]
        fields = {}
        stacked = False
        previous = ""
        for index,w in enumerate(group):
            key = label(w[4])
            if key == "part_number" and index+1 < len(group) and group[index+1][4].lower()=="name":
                key = "description"
            if key == "item" and w[4].lower().strip(".")=="no" and previous in ("part","article","identifying","find","drawing","drg","dag"):
                key = None
            if key == "part_number" and previous == "/":
                stacked = True
                key = None
            if key:
                if key == "item" and w[4].lower().strip(".") in ("find", "pos", "item", "s.no"):
                    fields[key] = w
                else:
                    fields.setdefault(key,w)
            previous = w[4].lower().strip(".")
        if {"item","quantity","description"} <= fields.keys():
            yield fields, stacked


def clean(value):
    return None if value in ("","-","—") else value


def parse_table(words, fields, stacked):
    cols = sorted(fields,key=lambda k:fields[k][0])
    head = fields["quantity"]
    scale = max(7, head[3]-head[1])
    baseline = center(head)
    left = fields[cols[0]][0]-scale*1.8
    right = fields[cols[-1]][2]+scale*(3 if cols[-1]=="item" else 10)
    edges = [fields[k][0]-scale*.7 for k in cols[1:]]
    buckets = {k:[] for k in cols}
    for w in words:
        if left <= w[0] < right and abs(center(w)-baseline)>scale*.8:
            buckets[cols[bisect_right(edges,w[0])]].append(w)
    anchors = []
    for w in buckets["item"]:
        if re.fullmatch(r"[A-Za-z]?\d+[A-Za-z]?",w[4]) and abs(w[0]-fields["item"][0]) < scale*3.5:
            anchors.append(w)
    def sequence(direction):
        result = []
        last = baseline
        for w in sorted(anchors,key=lambda w: direction*center(w)):
            gap = direction*(center(w)-last)
            if gap<=scale*.5:
                continue
            limit = max(3.9*scale, 2*median([abs(center(b)-center(a)) for a,b in zip(result,result[1:])])) if len(result)>1 else 4.6*scale
            if gap>limit:
                break
            result.append(w)
            last = center(w)
        return result
    anchors = max((sequence(1),sequence(-1)),key=len)
    ordered = sorted(anchors,key=center)
    rows = []
    for i,anchor in enumerate(ordered):
        y = center(anchor)
        lo = (center(ordered[i-1])+y)/2 if i else y-scale*1.25
        hi = (center(ordered[i+1])+y)/2 if i+1<len(ordered) else y+scale*1.25
        cells = {}
        parts = []
        for k,values in buckets.items():
            lines = []
            for w in sorted((w for w in values if lo<=center(w)<hi),key=center):
                if not lines or abs(center(w)-center(lines[-1][0]))>scale*.5:
                    lines.append([])
                lines[-1].append(w)
            strings = [" ".join(w[4] for w in sorted(line,key=lambda t:t[0])) for line in lines]
            if stacked and k=="description" and len(strings)>1:
                parts = [strings.pop()]
            cells[k] = " ".join(strings)
        desc = cells["description"]
        if not desc or re.search(r"\b(deleted|cancelled|omitted|not used)\b",desc,re.I):
            continue
        q = cells["quantity"].replace(",",".").strip()
        match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([A-Za-z]*)",q)
        extra = {k:v for k,v in cells.items() if k not in {"quantity","description","item","material","part_number"} and v}
        if match:
            n = float(match[1])
            q = int(n) if n.is_integer() else n
            if match[2]:
                extra["unit"] = match[2]
        elif q.upper() in ("AR","REF"):
            q = q.upper()
        else:
            continue
        rows.append(dict(item=anchor[4],quantity=q,description=desc,material=clean(cells.get("material","")),part_number=clean(" ".join(parts) or cells.get("part_number","")),extra=extra))
    for previous,current in zip(rows,rows[1:]):
        for key in ("description","material","part_number"):
            if str(current[key]).lower() in ('"',"-do-","do.","ditto"):
                current[key] = previous[key]
    return rows


def parse(words):
    tables = []
    for fields,stacked in headers(words):
        rows = parse_table(words,fields,stacked)
        if rows:
            tables.append({"assembly":None,"rows":rows})
    return tables

