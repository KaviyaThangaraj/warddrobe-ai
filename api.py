import base64
from datetime import datetime

from fastapi import FastAPI, HTTPException, UploadFile, File
from starlette import status

from models import ProfileUpdateInput
from user_profile import get_user_profile, create_default_profile, save_user_profile
from upload.vision.analyze_profile_photo import analyze_photo_features

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/users/me")
async def load_user_profile():
    profile = get_user_profile()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    profile.pop("photo", None)
    return profile


@app.post("/user")
async def create_profile():
    profile = get_user_profile()
    if profile:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    return create_default_profile()


@app.put("/user")
async def update_profile(payload: ProfileUpdateInput):
    profile = get_user_profile()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if payload.preferences:
        profile["preferences"] = payload.preferences.model_dump()

    if payload.measurements:
        profile["measurements"] = payload.measurements.model_dump()

    profile["last_updated"] = str(datetime.now())
    save_user_profile(profile)
    return {"message": "Profile updated", "profile": profile}


@app.post("/upload/image")
async def upload_image(image: UploadFile = File(...)):
    if not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file must be an image",
        )

    image_bytes = await image.read()
    profile = get_user_profile()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    profile["features"] = analyze_photo_features(image_bytes, image.content_type)
    profile["photo_mime_type"] = image.content_type
    profile["last_updated"] = str(datetime.now())
    save_user_profile(profile)

    return {"message": "Image uploaded", "profile": profile}
