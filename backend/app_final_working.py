# backend/app_final_working.py
import os
import json
from flask import Flask, jsonify, request
from web3 import Web3
from dotenv import load_dotenv
from datetime import datetime

app = Flask(__name__)

# Загрузка настроек
load_dotenv()

# Настройки
RPC_URL = os.getenv("RPC_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")
OWNER_ADDRESS = os.getenv("OWNER_ADDRESS")

print("🎓 Diploma Registry System - ВАШ РАБОЧИЙ КОНТРАКТ")
print("=" * 60)
print(f"📍 Контракт: {CONTRACT_ADDRESS}")
print(f"👤 Владелец: {OWNER_ADDRESS}")

# Подключение
w3 = Web3(Web3.HTTPProvider(RPC_URL))
if not w3.is_connected():
    print(f"❌ Не подключено")
    exit(1)

print(f"✅ Подключено к Sepolia")

# Загрузка ABI (используем из вашего файла)
with open("artifacts/DiplomaRegistry.json", "r") as f:
    contract_data = json.load(f)

contract = w3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=contract_data["abi"]
)

print(f"✅ Контракт загружен")
print(f"📡 API запущен на http://localhost:5000")
print("=" * 60)


# API Endpoints
@app.route('/api/health', methods=['GET'])
def health_check():
    """Проверка здоровья системы"""
    try:
        owner = contract.functions.owner().call()
        balance = w3.eth.get_balance(OWNER_ADDRESS)

        return jsonify({
            "status": "healthy",
            "contract_address": CONTRACT_ADDRESS,
            "contract_owner": owner,
            "owner_address": OWNER_ADDRESS,
            "balance_eth": float(w3.from_wei(balance, 'ether')),
            "network": "Sepolia Testnet",
            "block_number": w3.eth.block_number,
            "gas_price_gwei": float(w3.from_wei(w3.eth.gas_price, 'gwei'))
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/verify/<int:student_id>', methods=['GET'])
def verify_diploma(student_id):
    """Проверить диплом"""
    try:
        exists = contract.functions.verifyDiploma(student_id).call()

        if not exists:
            return jsonify({
                "exists": False,
                "student_id": student_id,
                "message": "Диплом не найден",
                "valid": False
            }), 200

        # Получаем детали
        ipfs_hash, timestamp, issued_by, _ = contract.functions.getDiploma(student_id).call()

        # Конвертируем время
        dt = datetime.fromtimestamp(timestamp) if timestamp > 0 else datetime.now()

        return jsonify({
            "exists": True,
            "valid": True,
            "student_id": student_id,
            "ipfs_hash": ipfs_hash,
            "timestamp": timestamp,
            "date": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "issued_by": issued_by,
            "ipfs_url": f"https://ipfs.io/ipfs/{ipfs_hash}" if ipfs_hash else None,
            "etherscan": f"https://sepolia.etherscan.io/address/{CONTRACT_ADDRESS}#readContract"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/diploma/<int:student_id>', methods=['GET'])
def get_diploma(student_id):
    """Получить детали диплома"""
    try:
        ipfs_hash, timestamp, issued_by, exists = contract.functions.getDiploma(student_id).call()

        if not exists:
            return jsonify({
                "error": "Диплом не найден",
                "student_id": student_id
            }), 404

        dt = datetime.fromtimestamp(timestamp) if timestamp > 0 else datetime.now()

        return jsonify({
            "student_id": student_id,
            "ipfs_hash": ipfs_hash,
            "timestamp": timestamp,
            "date": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "issued_by": issued_by,
            "exists": exists,
            "ipfs_url": f"https://ipfs.io/ipfs/{ipfs_hash}" if ipfs_hash else None
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/issue', methods=['POST'])
def issue_diploma():
    """Выпустить новый диплом"""
    try:
        data = request.json

        # Проверка данных
        if not data:
            return jsonify({"error": "Нет данных"}), 400

        if 'student_id' not in data:
            return jsonify({"error": "Отсутствует student_id"}), 400

        if 'ipfs_hash' not in data:
            return jsonify({"error": "Отсутствует ipfs_hash"}), 400

        student_id = int(data['student_id'])
        ipfs_hash = data['ipfs_hash']

        # Проверяем, не существует ли уже
        exists = contract.functions.verifyDiploma(student_id).call()
        if exists:
            return jsonify({
                "error": f"Диплом для студента #{student_id} уже существует"
            }), 400

        # Получаем nonce
        nonce = w3.eth.get_transaction_count(OWNER_ADDRESS, 'pending')

        # Создаем транзакцию
        tx = contract.functions.registerDiploma(
            student_id,
            ipfs_hash
        ).build_transaction({
            'from': OWNER_ADDRESS,
            'nonce': nonce,
            'gas': 300000,
            'gasPrice': w3.to_wei(2.5, 'gwei'),
            'chainId': w3.eth.chain_id
        })

        # Подписываем
        signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)

        # Отправляем
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        print(f"📤 Транзакция выпуска диплома отправлена: {tx_hash.hex()}")

        # Ждем подтверждения
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)

        if receipt.status == 1:
            return jsonify({
                "success": True,
                "message": "Диплом успешно выпущен",
                "student_id": student_id,
                "ipfs_hash": ipfs_hash,
                "transaction_hash": tx_hash.hex(),
                "block_number": receipt.blockNumber,
                "gas_used": receipt.gasUsed,
                "etherscan_url": f"https://sepolia.etherscan.io/tx/{tx_hash.hex()}",
                "contract_address": CONTRACT_ADDRESS
            }), 200
        else:
            return jsonify({
                "error": "Транзакция не прошла",
                "transaction_hash": tx_hash.hex()
            }), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/test', methods=['GET'])
def test():
    """Тестовая страница"""
    return jsonify({
        "message": "Diploma Registry API - ВАШ РАБОЧИЙ КОНТРАКТ",
        "version": "1.0",
        "contract_address": CONTRACT_ADDRESS,
        "owner_address": OWNER_ADDRESS,
        "endpoints": {
            "GET /api/health": "Проверка здоровья системы",
            "GET /api/verify/<student_id>": "Проверить диплом",
            "GET /api/diploma/<student_id>": "Получить детали диплома",
            "POST /api/issue": "Выпустить новый диплом",
            "GET /api/test": "Эта страница"
        },
        "example_issue": {
            "method": "POST",
            "url": "/api/issue",
            "body": {
                "student_id": 1001,
                "ipfs_hash": "QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco"
            }
        }
    })


if __name__ == '__main__':
    print("\n📚 Доступные эндпоинты:")
    print("   GET  /api/health")
    print("   GET  /api/verify/<id>")
    print("   GET  /api/diploma/<id>")
    print("   POST /api/issue")
    print("   GET  /api/test")
    print("\n🚀 Запуск сервера...")
    app.run(host='0.0.0.0', port=5000, debug=True)