"""Print a fresh Web Push VAPID keypair as DIBASO_WEB_PUSH_VAPID_* env lines plus the PEM private key."""

from dibaso_common.notifications import generate_vapid_keypair

pair = generate_vapid_keypair()
print("# dibaso Web Push / VAPID keypair")
print("DIBASO_WEB_PUSH_VAPID_PUBLIC_KEY=" + pair["public_key"])
print("DIBASO_WEB_PUSH_VAPID_PRIVATE_KEY=" + pair["private_key_der_base64"])
print("")
print("# Optional: PEM version if you prefer to store the private key as a file")
print(pair["private_key_pem"])
