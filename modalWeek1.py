import modal


import os
os.environ["MODAL_TOKEN_ID"] = "ak-2Hju32UKXPDIgeoyuhAbzv"
os.environ["MODAL_TOKEN_SECRET"] = "as-K7RqZ98aGRBLidfYGQBFeO"

from hello import app, hello, hello_europe
#%%
with app.run():
    reply=hello.local()
reply
#%%
with app.run():
    reply=hello.remote()
reply

Pricer = modal.Cls.from_name("pricer-service", "Pricer")
pricer = Pricer()
reply = pricer.price.remote("Quadcast HyperX condenser mic, connects via usb-c to your computer for crystal clear audio")
print(reply)
