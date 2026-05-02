from twilio.rest import Client

# Your Twilio credentials (from Twilio Console)
account_sid = "AC6931b267a3687934c0b49f2b0a1b6e1a"
auth_token = "95f31fa011c9bfda56ca7b9fd47b032d"

client = Client(account_sid, auth_token)


call = client.calls.create(
    to="+91 6361669841",
    from_="+19853063871",
    url="https://nona-illusionary-dollishly.ngrok-free.dev/ivr"
)

print("Call SID:", call.sid)
print("Status:", call.status)