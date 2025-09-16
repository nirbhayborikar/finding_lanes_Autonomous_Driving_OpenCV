# Step1: Load Image
# Step2: Grayscale convertion.
# Step3: Gaussian Blur.
# Step4: Canny Method
# step5: Find lanes (Region of interest) by creating mask
# step6: Bitwise_and operation
# step7: Hough Transform theory
# step8: hough transform 2
# step9: blend image
# step10:optimize to line display

import cv2
import numpy as np
import matplotlib.pyplot as plt

def make_coordinate(image, line_parameters):
    x1 = 290 # start
    x2 = 480
    y1 = 720 #start
    y2 = 422
    if not np.isnan(line_parameters).any():  # Assuming line_parameters is a numpy array
        slope, intercept = line_parameters
        y1 = image.shape[0]
        y2 = int(y1 * (3/5))  # 3/5 of the height
        x1 = int((y1 - intercept) / slope)
        x2 = int((y2 - intercept) / slope)
    return np.array([x1, y1, x2, y2])

def average_slope_intercept(image, lines):
    left_fit = []
    right_fit = []
    for line in lines:
        x1, y1, x2, y2 =line.reshape(4)
        parameters = np.polyfit((x1,x2),(y1,y2), 1)
        slope = parameters[0]
        intercept = parameters[1]
        if slope < 0:
            left_fit.append((slope,intercept))
        else:
            right_fit.append((slope,intercept))
        
        left_fit_average = np.average(left_fit, axis = 0)
        right_fit_average = np.average(right_fit, axis = 0)
        print(left_fit_average, "left line average")
        print(right_fit_average,"right line average")
        left_line = make_coordinate(image,left_fit_average)
        right_line = make_coordinate(image,right_fit_average)
        return np.array([left_line, right_line])

def canny(image):
    gray = cv2.cvtColor(lane_image, cv2.COLOR_RGB2GRAY) #### step2
    blur = cv2.GaussianBlur(gray,(5,5),0) # (gray,(5,5)---this is the kernel,0)#### Step3
    canny = cv2.Canny(blur, 50, 150) # why you taken 50 and 150 
    return canny
    #cv2.imshow('Gray_Scale_ Converted from RGB_result', gray)

def display_lines(image, lines):
    line_image = np.zeros_like(image)
    if lines is not None:
        for line in lines:
            print(line)
            x1, y1, x2, y2 = line.reshape(4) # converting in 1d array
            cv2.line(line_image, (x1,y1), (x2,y2), (255,0,0), 10) # display coordinate 255 is blue , 10 thickness 

    return line_image

def region_of_interest(image):
    height = image.shape[0] # height of the image 700 starting from top left
    triangle = np.array([[(200,height), (1100, height), (500,250)]]) # three points to create triangle. storing value of this triangle creation in numpy array
    mask = np.zeros_like(image) # createion of black maask of same image size and apply the above polygon on it.
    cv2.fillPoly(mask,triangle, 255) # this fill the mask with the triangle (  third argument -colour of pol  ygon is white)
    masked_image =  cv2.bitwise_and(image,mask)
    
    return masked_image
# n,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,FOR RUNNIG WITH  IMAGE


image = cv2.imread('/home/nirbhayborikar/opencv_env/personal_project/finding_lanes/test_image.jpeg')
lane_image =np.copy(image) # always make copy of loaded image this will keep the image loaded uninterpreted.

# canny_image = canny(lane_image)
# cropped_image = region_of_interest(canny_image)
# lines = cv2.HoughLinesP(cropped_image, 2, np.pi/180, 100, np.array([]), minLineLength=40, maxLineGap=5) #(image, resolution size of bin,resolution) polar bin small more precision not too small longer time to run
# # 1 degree to radian = pi/180 (checking in 1 degree interval )  and 2 here is the pixel 2 unit so if we have grid of 2 x2 one grid block at a time
# # 4th is threshold , 5th is empty array , 6th length of line in pixel, less than 40 pixel rejected , max distance between line 7th argument : so we will consider 5 pixel difference lines as same line
# average_lines = average_slope_intercept(lane_image,lines)
# line_image = display_lines(lane_image, average_lines)
# combine_image = cv2.addWeighted(lane_image, 0.8, line_image, 1, 1) 
# # 0,8 multiple with pixel of lane image decrese intensity, while 1 with line image more weighted , better define and more intensity
# # last 1 is gamma value whoch add to pixel


# cv2.imshow("result", combine_image)

# cv2.waitKey(0)

# cv2.waitKey(0) # infinitely until key press any

cap = cv2.VideoCapture('/home/nirbhayborikar/opencv_env/personal_project/finding_lanes_Autonomous_Driving_OpenCV/source_data/source_video.mp4')
# Get video properties for VideoWriter
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS))

# Define VideoWriter (output file, codec, fps, frame size)
output_path = '/home/nirbhayborikar/opencv_env/personal_project/finding_lanes_Autonomous_Driving_OpenCV/video/output_lane_detection.mp4'
fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # Codec for MP4
out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))

while(cap.isOpened()):
    _, frame = cap.read()
    

    canny_image = canny(frame)
    cropped_image = region_of_interest(canny_image)
    lines = cv2.HoughLinesP(cropped_image, 2, np.pi/180, 100, np.array([]), minLineLength=40, maxLineGap=5) #(image, resolution size of bin,resolution) polar bin small more precision not too small longer time to run
    # 1 degree to radian = pi/180 (checking in 1 degree interval )  and 2 here is the pixel 2 unit so if we have grid of 2 x2 one grid block at a time
    # 4th is threshold , 5th is empty array , 6th length of line in pixel, less than 40 pixel rejected , max distance between line 7th argument : so we will consider 5 pixel difference lines as same line
    average_lines = average_slope_intercept(frame,lines)
    line_image = display_lines(frame, average_lines)
    combine_image = cv2.addWeighted(frame, 0.8, line_image, 1, 1) 
    # 0,8 multiple with pixel of lane image decrese intensity, while 1 with line image more weighted , better define and more intensity
    # last 1 is gamma value whoch add to pixel

    out.write(combine_image) # write video / save

    cv2.imshow("result", combine_image)

    cv2.waitKey(1)
    # if cv2.waitKey(1) & 0xFF == ord('q'):
    #     break
        # cap.release()
        # cv2.destroyAllWindows()


