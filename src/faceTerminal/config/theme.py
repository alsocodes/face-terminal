class Theme:
    class Colors:
        # Page / chrome
        background = "#0B2036"  # app background (darker navy)
        surface = "#163f6b"  # brand navy (panels, camera background)
        surfaceLight = "#1F5288"  # lighter panel / hover
        border = "#2C6396"

        text = "#FFFFFF"
        textMuted = "#9FB8D3"

        online = "#2ECC71"
        offline = "#E74C3C"

        # State colors (drive borders, badges, status bar)
        idle = "#5B8DBF"
        waitingFace = "#29B6F6"
        ready = "#29B6F6"
        verifying = "#F5A623"
        success = "#2ECC71"
        failed = "#E74C3C"

        primary = waitingFace

    class Layout:
        margin = 24
        spacing = 18
        radius = 20

    class Font:
        family = "Segoe UI"
        small = 14
        normal = 18
        title = 24
        status = 28
        big = 42
        huge = 58
