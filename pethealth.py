#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime, timedelta

DATA_FILE = os.path.expanduser("~/.pet_health.json")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"pets": [], "checkups": [], "vaccines": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_next_id(items):
    if not items:
        return 1
    return max(item["id"] for item in items) + 1


def add_pet(args):
    data = load_data()
    pet_id = get_next_id(data["pets"])
    pet = {
        "id": pet_id,
        "name": args.name,
        "species": args.species,
        "birthday": args.birthday,
        "owner": args.owner,
    }
    data["pets"].append(pet)
    save_data(data)
    print(f"已添加宠物: {pet['name']} (ID: {pet_id})")


def add_checkup(args):
    data = load_data()
    pet = next((p for p in data["pets"] if p["id"] == args.id), None)
    if not pet:
        print(f"错误: 找不到ID为 {args.id} 的宠物")
        sys.exit(1)

    if not (0.01 <= args.weight <= 200):
        print("错误: 体重必须在 0.01kg 到 200kg 之间")
        sys.exit(1)

    checkup_id = get_next_id(data["checkups"])
    checkup = {
        "id": checkup_id,
        "pet_id": args.id,
        "date": args.date,
        "weight": args.weight,
        "notes": args.notes,
        "vet": args.vet,
    }
    data["checkups"].append(checkup)
    save_data(data)
    print(f"已添加体检记录: {pet['name']} - {args.date}")


def add_vaccine(args):
    data = load_data()
    pet = next((p for p in data["pets"] if p["id"] == args.id), None)
    if not pet:
        print(f"错误: 找不到ID为 {args.id} 的宠物")
        sys.exit(1)

    vaccine_date = datetime.strptime(args.date, "%Y-%m-%d").date()
    next_due_date = datetime.strptime(args.next_due, "%Y-%m-%d").date()
    if next_due_date <= vaccine_date:
        print("错误: 下次到期日期必须晚于接种日期")
        sys.exit(1)

    vaccine_id = get_next_id(data["vaccines"])
    vaccine = {
        "id": vaccine_id,
        "pet_id": args.id,
        "name": args.name,
        "date": args.date,
        "next_due": args.next_due,
    }
    data["vaccines"].append(vaccine)
    save_data(data)
    print(f"已添加疫苗记录: {pet['name']} - {args.name}")


def show_reminders(args):
    data = load_data()
    today = datetime.now().date()
    thirty_days_later = today + timedelta(days=30)

    upcoming = []
    for vaccine in data["vaccines"]:
        next_due = datetime.strptime(vaccine["next_due"], "%Y-%m-%d").date()
        if today <= next_due <= thirty_days_later:
            pet = next((p for p in data["pets"] if p["id"] == vaccine["pet_id"]), None)
            if pet:
                days_left = (next_due - today).days
                upcoming.append(
                    {
                        "pet": pet["name"],
                        "vaccine": vaccine["name"],
                        "next_due": vaccine["next_due"],
                        "days_left": days_left,
                    }
                )

    if not upcoming:
        print("30天内没有到期的疫苗接种")
        return

    upcoming.sort(key=lambda x: x["days_left"])
    print("30天内到期的疫苗接种提醒:")
    print("-" * 60)
    for item in upcoming:
        print(f"宠物: {item['pet']}")
        print(f"疫苗: {item['vaccine']}")
        print(f"到期日期: {item['next_due']}")
        print(f"剩余天数: {item['days_left']}天")
        print("-" * 60)


def show_history(args):
    data = load_data()
    pet = next((p for p in data["pets"] if p["id"] == args.id), None)
    if not pet:
        print(f"错误: 找不到ID为 {args.id} 的宠物")
        sys.exit(1)

    print(f"宠物档案: {pet['name']}")
    print("=" * 60)
    print(f"品种: {pet['species']}")
    print(f"生日: {pet['birthday']}")
    print(f"主人: {pet['owner']}")
    print()

    checkups = [c for c in data["checkups"] if c["pet_id"] == args.id]
    checkups.sort(key=lambda x: x["date"], reverse=True)

    print("体检历史:")
    print("-" * 60)
    if not checkups:
        print("暂无体检记录")
    else:
        for c in checkups:
            print(f"日期: {c['date']}")
            print(f"体重: {c['weight']}kg")
            print(f"医生: {c['vet']}")
            print(f"备注: {c['notes']}")
            print()

    vaccines = [v for v in data["vaccines"] if v["pet_id"] == args.id]
    vaccines.sort(key=lambda x: x["date"], reverse=True)

    print("疫苗记录:")
    print("-" * 60)
    if not vaccines:
        print("暂无疫苗记录")
    else:
        for v in vaccines:
            print(f"疫苗名称: {v['name']}")
            print(f"接种日期: {v['date']}")
            print(f"下次到期: {v['next_due']}")
            print()


def main():
    parser = argparse.ArgumentParser(description="宠物健康管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="添加宠物")
    add_parser.add_argument("name", help="宠物名称")
    add_parser.add_argument("--species", required=True, help="品种")
    add_parser.add_argument("--birthday", required=True, help="生日 (YYYY-MM-DD)")
    add_parser.add_argument("--owner", required=True, help="主人")
    add_parser.set_defaults(func=add_pet)

    checkup_parser = subparsers.add_parser("checkup", help="添加体检记录")
    checkup_parser.add_argument("id", type=int, help="宠物ID")
    checkup_parser.add_argument("--date", required=True, help="体检日期 (YYYY-MM-DD)")
    checkup_parser.add_argument("--weight", type=float, required=True, help="体重 (kg)")
    checkup_parser.add_argument("--notes", default="", help="备注")
    checkup_parser.add_argument("--vet", required=True, help="医生")
    checkup_parser.set_defaults(func=add_checkup)

    vaccine_parser = subparsers.add_parser("vaccine", help="添加疫苗记录")
    vaccine_parser.add_argument("id", type=int, help="宠物ID")
    vaccine_parser.add_argument("--name", required=True, help="疫苗名称")
    vaccine_parser.add_argument("--date", required=True, help="接种日期 (YYYY-MM-DD)")
    vaccine_parser.add_argument("--next-due", required=True, help="下次到期日期 (YYYY-MM-DD)")
    vaccine_parser.set_defaults(func=add_vaccine)

    remind_parser = subparsers.add_parser("remind", help="显示疫苗接种提醒")
    remind_parser.set_defaults(func=show_reminders)

    history_parser = subparsers.add_parser("history", help="显示宠物历史记录")
    history_parser.add_argument("id", type=int, help="宠物ID")
    history_parser.set_defaults(func=show_history)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
