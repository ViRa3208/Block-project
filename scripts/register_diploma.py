# register_diploma.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
import requests
import json


def register_diploma(student_id, ipfs_hash):
    """Зарегистрировать диплом через API"""

    url = "http://localhost:5000/api/issue"
    data = {
        "student_id": student_id,
        "ipfs_hash": ipfs_hash
    }

    try:
        print(f"📤 Отправка запроса на регистрацию диплома...")
        print(f"   Студент ID: {student_id}")
        print(f"   IPFS хэш: {ipfs_hash}")

        response = requests.post(url, json=data, timeout=30)
        result = response.json()

        print(f"📥 Ответ от сервера (код {response.status_code}):")

        if response.status_code == 200 and result.get("success"):
            print(f"\n✅ Диплом успешно зарегистрирован!")
            print(f"   Студент ID: {student_id}")
            print(f"   IPFS хэш: {ipfs_hash}")
            print(f"   Транзакция: {result.get('transaction_hash')}")
            print(f"   Блок: #{result.get('block_number')}")
            print(f"   Etherscan: {result.get('etherscan_url')}")
            return True
        else:
            print(f"\n❌ Ошибка при регистрации:")
            print(f"   Сообщение: {result.get('error', 'Unknown error')}")
            print(f"   Весь ответ: {json.dumps(result, indent=2, ensure_ascii=False)}")
            return False

    except requests.exceptions.ConnectionError:
        print(f"❌ Не удалось подключиться к серверу!")
        print(f"   Убедитесь, что API запущен: python backend/app_final_working.py")
        print(f"   Сервер должен быть доступен по: http://localhost:5000")
    except requests.exceptions.Timeout:
        print(f"❌ Таймаут подключения")
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {type(e).__name__}: {e}")


# Пример использования
if __name__ == "__main__":
    print("🎓 Регистрация диплома через API")
    print("=" * 50)

    # Проверка доступности сервера
    try:
        health_check = requests.get("http://localhost:5000/api/health", timeout=5)
        if health_check.status_code == 200:
            print("✅ Сервер API доступен")
        else:
            print(f"⚠️  Сервер ответил кодом {health_check.status_code}")
    except:
        print("❌ Сервер API не доступен!")
        print("   Запустите сервер в отдельном окне:")
        print("   cd C:\\Users\\Kirya\\PycharmProjects\\Vproject")
        print("   python backend/app_final_working.py")
        exit(1)

    # Вариант 1: Фиксированные тестовые данные
    print("\n📝 Регистрация тестового диплома...")
    register_diploma(1005, "QmTestHashPython1005")

    # Вариант 2: Ввод от пользователя (раскомментировать если нужно)
    """
    print("\n📝 Введите данные для регистрации:")
    student_id = input("ID студента (число): ").strip()
    ipfs_hash = input("IPFS хэш: ").strip()

    if student_id and ipfs_hash:
        register_diploma(int(student_id), ipfs_hash)
    else:
        print("❌ Необходимо ввести все данные")
    """

    print("\n" + "=" * 50)
    print("🎓 Для проверки диплома откройте в браузере:")
    print("   http://localhost:5000/api/verify/1005")
    print("=" * 50)