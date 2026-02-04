def test_package_exports_app():
    from android_use import app
    assert hasattr(app, "command")
