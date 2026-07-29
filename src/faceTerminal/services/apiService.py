import requests


class ApiService:
    def __init__(self):

        self.baseUrl = "http://192.168.18.45:3009"

    def verifyFace(
        self,
        passportNo: str,
        image: bytes,
    ):

        files = {
            "image": (
                "face.jpg",
                image,
                "image/jpeg",
            )
        }

        data = {
            "passportNo": passportNo,
        }

        response = requests.post(
            f"{self.baseUrl}/api/face/compare",
            files=files,
            data=data,
            timeout=10,
        )

        return response.json()
