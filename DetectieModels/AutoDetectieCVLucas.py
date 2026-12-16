import cv2
from _bron import open_bron
from webapp_stream import WebappStream
stream =WebappStream()
cap, is_img = open_bron('images&videos/cars_test2.mp4')

# Background Subtractor (werkt enkel met een stilstaande camera)
bgs = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=40, detectShadows=True)
kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))

MIN_OPP = 4000          # minimale oppervlakte van een auto in pixels, afhankelijk van vlieghoogte
MIN_VULLING = 0.7       # hoe "rechthoekig" de vorm moet zijn (0-1)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    fg = bgs.apply(frame)
    fg = cv2.threshold(fg, 200, 255, cv2.THRESH_BINARY)[1]   # schaduwen weg
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, kern)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kern, iterations=3)

    contouren, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contouren:
        opp = cv2.contourArea(c)
        if opp < MIN_OPP:
            continue
        rect = cv2.minAreaRect(c)                  # gedraaide rechthoek (past bij schuin rijdende auto's)
        (w, h) = rect[1]
        if w * h == 0 or opp / (w * h) < MIN_VULLING:   # geen rechthoek -> overslaan
            continue
        box = cv2.boxPoints(rect).astype(int)
        cv2.drawContours(frame, [box], 0, (0, 255, 0), 2)
    stream.send(frame)
    cv2.imshow('video', frame)
    if cv2.waitKey(25) & 0xFF == ord('q'):
        break

if is_img:
    cv2.waitKey(0)
cap.release()
cv2.destroyAllWindows()