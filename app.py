"""
NOISY_ECHIDNA Credit Union - Banking API
Race Condition Vulnerability Challenge

This application demonstrates a classic Time-of-Check-Time-of-Use (TOCTOU)
race condition in a banking transfer system.
"""

from flask import Flask, request, jsonify, render_template
from datetime import datetime
import time
import threading
import secrets

app = Flask(__name__)

# Thread lock for demonstration (intentionally not used everywhere)
balance_lock = threading.Lock()

# In-memory database (resets on restart)
accounts = {
    "dr_tachyglossus": {
        "name": "Dr. Tachyglossus Aculeatus",
        "balance": 100.00,
        "account_number": "ECHIDNA-2024-001",
        "role": "researcher"
    },
    "spike_mcdigger": {
        "name": "Spike McDigger",
        "balance": 50.00,
        "account_number": "ECHIDNA-2024-002",
        "role": "researcher"
    },
    "admin": {
        "name": "Division 5 Administrator",
        "balance": 10000.00,
        "account_number": "ECHIDNA-2024-042",
        "role": "admin"
    }
}

# Transaction log
transactions = []
transaction_counter = 0

# Flag
FLAG = "FLAG{echidnas_dig_fast_and_race_conditions_execute_faster}"

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/api/account/<username>', methods=['GET'])
def get_account(username):
    """Get account information"""
    if username not in accounts:
        return jsonify({"error": "Account not found"}), 404
    
    account = accounts[username].copy()
    # Don't expose full account details
    return jsonify({
        "username": username,
        "name": account["name"],
        "balance": account["balance"],
        "account_number": account["account_number"]
    })

@app.route('/api/transfer', methods=['POST'])
def transfer():
    """
    Transfer funds between accounts
    
    VULNERABLE: Race condition in balance check
    Time-of-Check-Time-of-Use (TOCTOU) vulnerability
    """
    global transaction_counter
    
    data = request.get_json()
    
    # Validate input
    if not data or 'from' not in data or 'to' not in data or 'amount' not in data:
        return jsonify({"error": "Missing required fields: from, to, amount"}), 400
    
    from_user = data['from']
    to_user = data['to']
    amount = float(data['amount'])
    memo = data.get('memo', '')
    
    # Validate accounts exist
    if from_user not in accounts:
        return jsonify({"error": f"Source account '{from_user}' not found"}), 404
    if to_user not in accounts:
        return jsonify({"error": f"Destination account '{to_user}' not found"}), 404
    
    # Validate amount
    if amount <= 0:
        return jsonify({"error": "Amount must be positive"}), 400
    
    # VULNERABILITY: Time-of-Check (TOC)
    # Check balance without holding lock
    if accounts[from_user]["balance"] < amount:
        return jsonify({
            "error": "Insufficient funds",
            "balance": accounts[from_user]["balance"],
            "requested": amount
        }), 400
    
    # Simulate processing delay (makes race condition easier to exploit)
    time.sleep(0.01)
    
    # VULNERABILITY: Time-of-Use (TOU)
    # Deduct balance without re-checking (window for race condition)
    accounts[from_user]["balance"] -= amount
    accounts[to_user]["balance"] += amount
    
    # Log transaction
    transaction_counter += 1
    transaction = {
        "id": transaction_counter,
        "from": from_user,
        "to": to_user,
        "amount": amount,
        "memo": memo,
        "timestamp": datetime.now().isoformat(),
        "from_balance_after": accounts[from_user]["balance"],
        "to_balance_after": accounts[to_user]["balance"]
    }
    transactions.append(transaction)
    
    # Check for successful exploit
    success_message = "Transfer successful! Your spines are sharp today! 🦔"
    
    # If negative balance achieved, they've exploited the race condition!
    if accounts[from_user]["balance"] < 0:
        success_message = f"🎯 EXPLOIT SUCCESSFUL! Negative balance achieved! {FLAG}"
    
    # Easter egg: if exactly 42 transactions
    if transaction_counter == 42:
        success_message += " (Transaction #42 - The Answer to Everything!)"
    
    return jsonify({
        "status": "success",
        "message": success_message,
        "transaction_id": transaction_counter,
        "from_balance": accounts[from_user]["balance"],
        "to_balance": accounts[to_user]["balance"],
        "flag": FLAG if accounts[from_user]["balance"] < 0 else None
    })

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    """Get transaction history"""
    username = request.args.get('username')
    
    if username:
        user_transactions = [
            t for t in transactions 
            if t['from'] == username or t['to'] == username
        ]
        return jsonify({"transactions": user_transactions})
    
    return jsonify({"transactions": transactions})

@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset all accounts to initial state"""
    global transaction_counter, transactions
    
    accounts["dr_tachyglossus"]["balance"] = 100.00
    accounts["spike_mcdigger"]["balance"] = 50.00
    accounts["admin"]["balance"] = 10000.00
    
    transactions = []
    transaction_counter = 0
    
    return jsonify({
        "status": "success",
        "message": "All accounts reset to initial balances. Ready for another dig! 🦔"
    })

@app.route('/api/stats', methods=['GET'])
def stats():
    """Get statistics about exploitation attempts"""
    negative_balances = {
        user: data["balance"] 
        for user, data in accounts.items() 
        if data["balance"] < 0
    }
    
    return jsonify({
        "total_transactions": transaction_counter,
        "accounts_with_negative_balance": len(negative_balances),
        "negative_balances": negative_balances,
        "exploited": len(negative_balances) > 0
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🦔 NOISY_ECHIDNA Credit Union - Banking API")
    print("=" * 60)
    print("")
    print("Challenge: Exploit the race condition in /api/transfer")
    print("Goal: Achieve negative account balance")
    print("")
    print("Accounts:")
    for username, data in accounts.items():
        print(f"  • {username}: ${data['balance']:.2f}")
    print("")
    print("Starting server on http://localhost:5000")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
