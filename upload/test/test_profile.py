from user_profile import get_user_profile, create_default_profile, save_user_profile

profile = get_user_profile()
print(f"profile details: {profile}")

profile = create_default_profile()
print(f"created profile: {profile}")

profile["measurements"]["height"] = "5"
save_user_profile(profile)
print(f"saved profile: {profile}")

profile = get_user_profile()
print(f"profile details: {profile}")
