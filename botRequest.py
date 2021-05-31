import requests
class BotRequests(object):
    def __init__(self, token) -> None:
        self.token = token

    def POST(self, url, data):
        return requests.post(url,
            json=data, headers={"Authorization": f"Bot {self.token}"})
    def GET(self, url):
        return requests.get(url,
            headers={"Authorization": f"Bot {self.token}"})
    def DELETE(self, url):
        return requests.delete(url,
            headers={"Authorization": f"Bot {self.token}"})
