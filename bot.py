import os
import requests
from web3 import Web3
from dotenv import load_dotenv

# Load .env
load_dotenv()

# Konfigurasi
TOKEN_CONTRACT = "0x694344b300d3a27d97aca3fd3bb7c58dcb14f4b1"
WALLETS = {
    "wajexyz": "0x4185E4C00FF0257003e9F7c55653fd9585314a82"
}

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
POLYGON_RPC = os.getenv("POLYGON_RPC")

# Connect ke RPC Polygon
w3 = Web3(Web3.HTTPProvider(POLYGON_RPC))

# ABI minimal untuk ERC-20
ERC20_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    }
]

# Inisialisasi contract ASTA
contract = w3.eth.contract(address=Web3.to_checksum_address(TOKEN_CONTRACT), abi=ERC20_ABI)

# Ambil desimal dan simbol token
decimals = contract.functions.decimals().call()
symbol = contract.functions.symbol().call()

def get_token_balance(address):
    try:
        balance_raw = contract.functions.balanceOf(Web3.to_checksum_address(address)).call()
        return balance_raw / (10 ** decimals)
    except Exception as e:
        print(f"⚠️ Error saat ambil saldo: {e}")
        return None

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text
    }
    requests.post(url, data=data)

def main():
    for name, wallet in WALLETS.items():
        balance = get_token_balance(wallet)
        if balance is not None:
            message = f"💰 Saldo {symbol} untuk {name}:\n{balance:.4f} {symbol}"
        else:
            message = f"⚠️ Gagal ambil saldo {symbol} untuk {name}"
        print(message)
        send_telegram_message(message)

if __name__ == "__main__":
    main()
