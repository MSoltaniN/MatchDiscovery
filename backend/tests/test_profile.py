from backend.app.profile import SearchProfile, load_profile, save_profile, community_topic

def test_profile_roundtrip(tmp_path):
    path = tmp_path / "data" / "profile.json"
    assert load_profile(path).goal == ""
    profile = SearchProfile(goal="Community discovery", criteria="Discussion", age="30", lang="fa")
    save_profile(path, profile)
    assert load_profile(path) == profile
    assert "age" not in community_topic(profile)
