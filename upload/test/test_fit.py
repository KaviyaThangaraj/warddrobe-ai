import json

from upload.vision.dress_analyzer import analyze_clothing_image
from upload.vision.fit_analyzer import analyze_fit

clothing_details = analyze_clothing_image("data/uploads/red_dress.jpg")
print("clothing_details:", json.dumps(clothing_details, indent=2))

print("\nAnalyzing fit...")
fit = analyze_fit(clothing_details)
print("Fit:", json.dumps(fit, indent=2))
