import requests as rq, json



class HooksPaymentQuery:

    PAYMENT_TYPE = [
        "MONCASH",
        "NATCASH",
    ]

    def send_rq_from_server(self, token):
        try:
            response = rq.post("", headers={}, json={})
        except ConnectionAbortedError as e:
            print(e)
        except ConnectionRefusedError as e:
            print(e)
        else:
            print(response)
            