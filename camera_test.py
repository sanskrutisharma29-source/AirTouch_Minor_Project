import cv2

for index in range(5):

    print("Checking camera:", index)

    camera = cv2.VideoCapture(index, cv2.CAP_DSHOW)

    if camera.isOpened():

        success, frame = camera.read()

        if success:
            print("Camera working at index:", index)

            cv2.imshow("AirTouch Camera Test", frame)
            cv2.waitKey(3000)
            cv2.destroyAllWindows()

            camera.release()
            break

    camera.release()

else:
    print("No working camera found!")