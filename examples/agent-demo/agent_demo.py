#!/usr/bin/env python3

import os
import sys
from dotenv import load_dotenv
from sice_sdk import SICEscrow

load_dotenv()

# Configuration
SIC_MAINNET = os.getenv('SIC_MAINNET', 'false') == 'true'
POSTER_KEY = os.getenv('POSTER_KEY', 'placeholder_poster_key')
WORKER_KEY = os.getenv('WORKER_KEY', 'placeholder_worker_key')
USDC_AMOUNT = 1

# Initialize SICEscrow
escrow = SICEscrow(mainnet=SIC_MAINNET)

# Post a bounty
bounty_id = escrow.post_bounty(amount=USDC_AMOUNT, poster_key=POSTER_KEY)
print(f'Bounty posted with ID: {bounty_id}')

# Assign the bounty to a worker
escrow.assign_bounty(bounty_id=bounty_id, worker_key=WORKER_KEY)
print(f'Bounty assigned to worker with key: {WORKER_KEY}')

# Submit work
escrow.submit_work(bounty_id=bounty_id, worker_key=WORKER_KEY)
print(f'Work submitted for bounty ID: {bounty_id}')

# Accept the work
escrow.accept_work(bounty_id=bounty_id, poster_key=POSTER_KEY)
print(f'Work accepted for bounty ID: {bounty_id}')

# Finalize the bounty
escrow.finalize_bounty(bounty_id=bounty_id, poster_key=POSTER_KEY)
print(f'Bounty finalized with ID: {bounty_id}')
