from web3 import Web3

ganache_url = "http://127.0.0.1:7545"
web3 = Web3(Web3.HTTPProvider(ganache_url))

account = web3.eth.accounts[0]

def log_to_blockchain(message):

    tx = {
        'from': account,
        'to': account,
        'value': 0,
        'gas': 300000,   # 🔥 FIXED (important)
        'gasPrice': web3.to_wei('20', 'gwei'),
        'nonce': web3.eth.get_transaction_count(account),
        'data': web3.to_hex(text=message)
    }

    tx_hash = web3.eth.send_transaction(tx)
    return tx_hash.hex()