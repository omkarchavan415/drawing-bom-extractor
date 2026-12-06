"""OCR short text fragments in a dense block so isolated quantities survive OCR."""
import cv2
import numpy as np
import pytesseract


def read_fragments(ink, scale):
    joined = cv2.dilate(ink, np.ones((2,5),np.uint8))
    contours = cv2.findContours(joined, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
    boxes = sorted((cv2.boundingRect(c) for c in contours), key=lambda b:(b[1],b[0]))
    boxes = [b for b in boxes if 7 <= b[3] <= 60 and 4 <= b[2] <= 850]
    result = []
    # Keep a map from each strip in the OCR image to its original page coordinates.
    for offset in range(0,len(boxes),160):
        batch = boxes[offset:offset+160]
        placements = []
        x = y = 15
        row_height = 0
        for left,top,w,h in batch:
            if x+w>1250:
                x = 15
                y += row_height+24
                row_height = 0
            placements.append((x,y,left,top,w,h))
            row_height = max(row_height,h)
            x += w+36
        canvas = np.full((y+row_height+15,1300),255,np.uint8)
        for x,y,left,top,w,h in placements:
            canvas[y:y+h,x:x+w] = 255-ink[top:top+h,left:left+w]
        data = pytesseract.image_to_data(canvas, config="--psm 6", output_type=pytesseract.Output.DICT)
        for i,text in enumerate(data["text"]):
            if not text.strip():
                continue
            a,b,w,h = [data[key][i] for key in ("left","top","width","height")]
            for x,y,left,top,width,height in placements:
                if x-2 <= a+w/2 <= x+width+2 and y-2 <= b+h/2 <= y+height+2:
                    px,py = left+a-x,top+b-y
                    result.append((px/scale,py/scale,(px+w)/scale,(py+h)/scale,text))
                    break
    return result
