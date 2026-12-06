# Extraction notes

The digital reader uses PyMuPDF word positions. For scans, OpenCV estimates the
page tilt, removes grid lines, and groups ink into short text fragments. Tesseract
reads batches of those fragments. Their word boxes are then mapped back to the
drawing, so both readers share one table parser.

The parser recognizes combinations of item, quantity and description headers,
orders the columns by their positions, and looks on either side of the header for
aligned item numbers. It groups cell text between adjacent item rows, splits a
stacked description/number column and normalizes quantities. It excludes rows
marked deleted or unused. Filename and page number do not select parsing rules.

## Known limitations

OCR can misread short numbers or omit an item completely. Broken headers and
very uneven spacing can prevent detection. A gap in the item column can truncate
a table. Nearby labels can enter the final column. Merged cells, wrapped lines
and ambiguous ditto marks still require review. Assembly identification, balloon
matching and joining continuations across sheets are outside this implementation.
The application preserves the page where each detected row occurs.

With another week I would label a held-out sample of scanned cells, measure row
recall and field accuracy separately, and prioritize recovering missing item
numbers from the ruled grid. The format validator only checks JSON structure.
