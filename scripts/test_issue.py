#!/usr/bin/env python3
"""
Тестовый скрипт для выпуска диплома
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from backend.blockchain import DiplomaContract


def main():
    print("🎓 Тест: Выпуск диплома")
    print("=" * 50)

    try:
        # Инициализация
        contract = DiplomaContract()

        # Ввод данных
        student_id = input("Введите ID студента (число): ").strip()
        ipfs_hash = input("Введите IPFS хэш документа: ").strip()
        student_name = input("Введите имя студента (опционально): ").strip() or "Test Student"
        university = input("Введите университет (опционально): ").strip() or "Test University"

        print(f"\n📝 Данные для выпуска:")
        print(f"  ID студента: {student_id}")
        print(f"  Имя: {student_name}")
        print(f"  Университет: {university}")
        print(f"  IPFS хэш: {ipfs_hash}")

        confirm = input("\n✅ Выпустить диплом? (y/n): ").strip().lower()

        if confirm != 'y':
            print("❌ Отменено")
            return

        # Выпуск диплома
        print("\n⏳ Отправка транзакции в блокчейн...")
        result = contract.register_diploma(
            student_id=int(student_id),
            ipfs_hash=ipfs_hash,
            student_name=student_name,
            university=university
        )

        if result['success']:
            print("\n🎉 Диплом успешно выпущен!")
            print(f"  Транзакция: {result['transaction_hash']}")
            print(f"  Блок: #{result['block_number']}")
            print(f"  ID студента: #{result['student_id']}")

            # Проверяем запись
            print("\n🔍 Проверка записи...")
            verification = contract.verify_diploma(student_id)
            print(f"  Статус: {verification['status']}")

        else:
            print(f"\n❌ Ошибка: {result.get('error', 'Unknown error')}")

    except ValueError as e:
        print(f"❌ Ошибка ввода: {e}")
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")


if __name__ == "__main__":
    main()