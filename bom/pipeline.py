from pathlib import Path
import pymupdf
from .reader import words
from .parser import parse


def extract_pdf(source, name=None):
    document = pymupdf.open(stream=source,filetype="pdf") if isinstance(source,bytes) else pymupdf.open(source)
    with document:
        pages = [{"page":i,"boms":parse(words(page))} for i,page in enumerate(document,1)]
    return {"file":name or Path(source).name,"pages":pages}
