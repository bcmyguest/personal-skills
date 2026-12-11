from .client import Client


def make_client(url):
    return Client(url)
