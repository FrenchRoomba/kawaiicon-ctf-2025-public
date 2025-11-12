#!/usr/bin/env nix-shell
#! nix-shell --pure -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i python3 -p python3 -p python3Packages.requests -p cacert
from requests import Session
import secrets
import random
import string
import sys
from urllib.parse import urljoin
from pprint import pprint

BASE_URL = sys.argv[1] if len(sys.argv) == 2 else "http://localhost:3001"

class StonksSession(Session):
    class APIError(Exception):
        def __init__(self, response_json):
            response_extras = {**response_json}
            del response_extras["message"]

            extra = ""
            if len(response_extras):
                extra = f": {response_extras}"
            super().__init__(f"{response_json['message']}" + extra)

    def __init__(self, base_url=None):
        super().__init__()
        self.base_url = base_url

    def request(self, method, url, *args, **kwargs):
        joined_url = urljoin(self.base_url, url)
        return super().request(method, joined_url, *args, **kwargs)


    def api_request(self, method, endpoint, data = None):
        kwargs = dict()
        if data is not None:
            kwargs["json"] = data
        
        r = self.request(method, urljoin("/api/", endpoint), **kwargs)

        j = r.json()

        if r.status_code != 200:
            raise StonksSession.APIError(j)
   
        return j

    def api_post(self, endpoint, data):
        return self.api_request("POST", endpoint, data)
    
    def api_get(self, endpoint):
        return self.api_request("GET", endpoint)
    
    def api_delete(self, endpoint):
        return self.api_request("DELETE", endpoint)
    

    def stock_create(self, ticker, total_shares = 100):
        return self.api_post(f"stock/{ticker}", dict(total_shares=total_shares))
    
    def stock_delist(self, ticker):
        return self.api_delete(f"stock/{ticker}")
    
    def stock_info(self, ticker):
        return self.api_get(f"stock/{ticker}")
    
    def stock_sell(self, ticker, amount, price):
        return self.api_post(f"stock/{ticker}/sell", dict(
            stock_amount=amount,
            price=price
            ))
    
    def stock_buy(self, ticker, order_id):
        return self.api_post(f"stock/{ticker}/buy", dict(
            order_id = order_id
            ))
    
    def stock_split(self, ticker, ratio):
        return self.api_post(f"stock/{ticker}/split", data=dict(ratio=ratio))
    
    def stock_minutes(self, ticker):
        return self.api_get(f"stock/{ticker}/minutes")




def make_account():
    s = StonksSession(BASE_URL)

    username = secrets.token_hex(16)
    password = secrets.token_hex(16)

    s.api_post("auth/signup", dict(username=username, password=password))
    s.api_post("auth/signin", dict(username=username, password=password))


    return s


stock_ticker = ''.join(random.choices(string.ascii_uppercase, k=3)) # 3 character ticker code

s1 = make_account()
s2 = make_account()

s1.stock_create(stock_ticker, 1)

# Get stock amount stored as a float in DB
for _ in range(4):
    s1.stock_split(stock_ticker, 2**16)

# Sell a single stock to the other account
sale = s1.stock_sell(stock_ticker, 1, 1)
s2.stock_buy(stock_ticker, sale["order_id"])

s1.stock_delist(stock_ticker)

pprint(s1.stock_info(stock_ticker))

pprint(s2.stock_minutes(stock_ticker))


