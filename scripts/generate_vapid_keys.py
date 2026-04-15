from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMON_SRC = ROOT / 'libs' / 'dibaso_common' / 'src'
if str(COMMON_SRC) not in sys.path:
    sys.path.insert(0, str(COMMON_SRC))

from dibaso_common.notifications import generate_vapid_keypair


def main() -> None:
    pair = generate_vapid_keypair()
    print('# dibaso Web Push / VAPID keypair')
    print('DIBASO_WEB_PUSH_VAPID_PUBLIC_KEY=' + pair['public_key'])
    print('DIBASO_WEB_PUSH_VAPID_PRIVATE_KEY=' + pair['private_key_der_base64'])
    print('')
    print('# Optional: PEM version if you prefer to store the private key as a file')
    print(pair['private_key_pem'])


if __name__ == '__main__':
    main()
