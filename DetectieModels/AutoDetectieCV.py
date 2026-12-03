import os
DEVICE = os.getenv("DETECT_DEVICE", "cpu")
#import libraries of python opencv
import cv2
import numpy as np

# capture video/ video path
cap = cv2.VideoCapture('images&videos/cars_test2.mp4') # mp4 input
#cap = cv2.VideoCapture(0) # camera input    

# test frames verlagen van video 
fps_in = cap.get(cv2.CAP_PROP_FPS)
fps_uit = 10
stap = max(1, round(fps_in / fps_uit))

b, h = int(cap.get(3)), int(cap.get(4))
uit = cv2.VideoWriter('images&videos/output.mp4', cv2.VideoWriter_fourcc(*'mp4v'), fps_uit, (b, h))

i = 0

#use trained cars XML classifiers
#car_cascade = cv2.CascadeClassifier(cv2.data.haarcascades +'haarcascade_cars.xml')
car_cascade = cv2.CascadeClassifier('haarcascade_cars.xml')


#read until video is completed
while True:
    #capture frame by frame
    ret, frame = cap.read()

    #fps verlagen
    if not ret:
        break
    if i % stap == 0:
        uit.write(frame)
    i += 1

    #convert video into gray scale of each frames
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    #detect cars in the video
    cars = car_cascade.detectMultiScale(gray, 1.1, 3)
    #cv2.im_write(cars)

    #to draw a rectangle in each cars 
    for (x,y,w,h) in cars:
        cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),2)
        cv2.imshow('video', frame)
        crop_img = frame[y:y+h,x:x+w]

     #press Q on keyboard to exit
    if cv2.waitKey(25) & 0xFF == ord('q'):
        break


#release the video-capture object
cap.release()

#fps verlagen
uit_release()

#close all the frames
cv2.destroyAllWindows()