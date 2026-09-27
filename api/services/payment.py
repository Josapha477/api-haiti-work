import requests, json
from django.conf import settings


DEBUG = settings.DEBUG
CLIENT_ID = settings.MONCASH_CLIENT_ID
CLIENT_SECRET = settings.MONCASH_CLIENT_SECRET


class HooksPaymentQuery:

    PAYMENT_TYPE = [
        "MONCASH",
        "NATCASH",
    ]

    def get_token(self):
        pass