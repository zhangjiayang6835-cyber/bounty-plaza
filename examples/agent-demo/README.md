# Autonomous Agent Demo

This script demonstrates the full lifecycle of a bounty using the SIC SDK, including posting, assigning, submitting, accepting, and finalizing a bounty. It uses two distinct keys: one for the poster and one for the worker.

## Usage

1. Ensure you have the required dependencies installed:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up your environment variables in a `.env` file:
   ```env
   POSTER_KEY=your_poster_key
   WORKER_KEY=your_worker_key
   SIC_MAINNET=false  # Set to true if you want to use the Base mainnet
   ```

3. Run the script:
   ```bash
   python agent_demo.py
   ```

## Notes

- The script is safe by default and will not perform any writes unless explicitly enabled.
- It uses placeholder keys in the documentation and refuses to use the Base mainnet unless `SIC_MAINNET=true` is set.
