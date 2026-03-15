import os

from upload.vision.dress_analyzer import analyze_clothing_image

print("Running from:", os.getcwd())
print("File exists:", os.path.exists("data/uploads/red_dress.jpg"))

image_details = analyze_clothing_image("data/uploads/red_dress.jpg")
print(image_details)
