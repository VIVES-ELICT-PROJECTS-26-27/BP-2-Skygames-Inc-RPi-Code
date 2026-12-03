import cv2
from _bron import HERE, open_bron

cap, is_img = open_bron('images&videos/cars_test2.mp4')

# test frames verlagen van video
fps_in = cap.get(cv2.CAP_PROP_FPS) or 30
fps_uit = 10
stap = max(1, round(fps_in / fps_uit))

b, h = int(cap.get(3)), int(cap.get(4))
uit = cv2.VideoWriter('images&videos/output.mp4', cv2.VideoWriter_fourcc(*'mp4v'), fps_uit, (b, h))

# getrainde Haar classifier voor auto's (draait op CPU)
car_cascade = cv2.CascadeClassifier(str(HERE / 'haarcascade_cars.xml'))

i = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break
    if i % stap == 0:
        uit.write(frame)
    i += 1

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cars = car_cascade.detectMultiScale(gray, 1.1, 3)

    for (x, y, w, h) in cars:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imshow('video', frame)
    if cv2.waitKey(25) & 0xFF == ord('q'):
        break

if is_img:
    cv2.waitKey(0)
cap.release()
uit.release()
cv2.destroyAllWindows()