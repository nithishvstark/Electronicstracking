import csv
import json

# All records are stored using their IDs as dictionary keys.
customers = {}
devices = {}
technicians = {}
parts = {}
services = {}
updates = []
usage = []

# CSV filenames and their column names
tables = {
    "customers": customers, "devices": devices,
    "technicians": technicians, "spare_parts": parts
}
fields = {
    "customers": ["name", "contact", "email", "address"],
    "devices": ["customer_id", "type", "brand", "model", "serial", "purchase_date"],
    "technicians": ["name", "specialization", "contact", "available"],
    "spare_parts": ["name", "price", "quantity", "reorder_level"]
}
today = ""

# ---------- FILE HANDLING ----------
def load_data():
    for name in tables:
        try:
            with open(name + ".csv", "r", newline="") as file:
                for row in csv.DictReader(file):
                    key = row.pop("id")
                    for field in ["price", "quantity", "reorder_level"]:
                        if field in row:
                            row[field] = int(row[field])
                    tables[name][key] = row
        except FileNotFoundError:
            pass
    services.update(read_json("service_requests.json", {}))
    updates.extend(read_json("repair_updates.json", []))
    usage.extend(read_json("part_usage.json", []))

def read_json(filename, empty):
    try:
        with open(filename, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return empty

def save_data():
    for name in tables:
        with open(name + ".csv", "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["id"] + fields[name])
            for key in tables[name]:
                row = [key]
                for field in fields[name]:
                    row.append(tables[name][key][field])
                writer.writerow(row)
    for filename, data in [("service_requests.json", services),
                           ("repair_updates.json", updates), ("part_usage.json", usage)]:
        with open(filename, "w") as file:
            json.dump(data, file, indent=4)

# ---------- BASIC INPUT FUNCTIONS ----------
def number(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value >= 0:
                return value
        except ValueError:
            pass
        print("Enter a non-negative whole number.")

def required(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field is required.")

def choose(prompt, options):
    while True:
        value = input(prompt).strip().title()
        if value in options:
            return value
        print("Choose from:", options)

# Convert a date to a day number so dates can be subtracted.
# Leap years are included, without using a date/time library.
def day_number(value):
    year, month, day = map(int, value.split("-"))
    if year < 1 or month < 1 or month > 12:
        raise ValueError("Invalid date")
    months = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        months[1] = 29
    if day < 1 or day > months[month - 1]:
        raise ValueError("Invalid date")
    y = year - 1
    return 365*y + y//4 - y//100 + y//400 + sum(months[:month-1]) + day

def get_date(prompt):
    while True:
        value = input(prompt + " (YYYY-MM-DD): ").strip()
        try:
            if len(value) == 10 and value[4] == "-" and value[7] == "-":
                day_number(value)
                return value
        except ValueError:
            pass
        print("Enter a valid date.")

def show(key, record):
    print(key)
    for field in record:
        print(" ", field.replace("_", " ").title() + ":", record[field])

# ---------- CUSTOMER, DEVICE, TECHNICIAN AND PARTS ----------
def enter_record(name, key):
    record = {}
    for field in fields[name]:
        prompt = field.replace("_", " ").title() + ": "
        if field in ["price", "quantity", "reorder_level"]:
            record[field] = number(prompt)
        elif field == "available":
            record[field] = choose("Available (Yes/No): ", ["Yes", "No"])
        elif field == "purchase_date":
            record[field] = get_date("Purchase date")
            if record[field] > today:
                print("Purchase date cannot be in the future.")
                return
        else:
            record[field] = required(prompt)
        if field == "contact":
            if not record[field].isdigit() or len(record[field]) != 10:
                print("Enter a 10-digit contact number.")
                return
        if field == "email" and ("@" not in record[field] or "." not in record[field]):
            print("Enter a valid email address.")
            return
        if field == "customer_id":
            record[field] = record[field].upper()
            if record[field] not in customers:
                print("Register the customer first.")
                return
        if field == "serial":
            for did in devices:
                if did != key and devices[did]["serial"] == record[field]:
                    print("Serial number already exists.")
                    return
    return record

def in_use(name, key):
    if name == "customers":
        for d in devices.values():
            if d["customer_id"] == key:
                return True
    elif name == "spare_parts":
        for u in usage:
            if u["part_id"] == key:
                return True
    else:
        field = "device_id"
        if name == "technicians":
            field = "technician_id"
        for s in services.values():
            if s[field] == key:
                return True
    return False

def record_menu(name):
    data = tables[name]
    while True:
        print("\n---", name.upper(), "---")
        print("1. Add  2. Display  3. Search  4. Update  5. Delete  0. Back")
        choice = input("Choice: ")
        if choice == "0":
            return
        if choice == "2":
            for key in data:
                show(key, data[key])
        elif choice == "3":
            word = required("Search ID or details: ").lower()
            found = False
            for key in data:
                if word in key.lower() or word in str(data[key].values()).lower():
                    show(key, data[key])
                    found = True
            if not found:
                print("No records found.")
        elif choice in ["1", "4", "5"]:
            key = required("ID: ").upper()
            if choice == "1" and key in data:
                print("ID already exists.")
            elif choice != "1" and key not in data:
                print("ID not found.")
            elif choice == "5":
                if in_use(name, key):
                    print("Cannot delete a linked record.")
                else:
                    del data[key]
                    save_data()
            else:
                record = enter_record(name, key)
                if record is not None:
                    data[key] = record
                    save_data()
                    print("Saved.")
        else:
            print("Invalid choice.")

# ---------- SERVICE AND REPAIR ----------
def completed(s):
    return s["status"] in ["Completed", "Delivered"]

def pending(s):
    return not completed(s) and s["status"] != "Cancelled"

def save_update(sid):
    updates.append({"service_id": sid, "date": today,
                    "status": services[sid]["status"]})
    save_data()

def new_service():
    sid = required("Service ID: ").upper()
    did = required("Device ID: ").upper()
    if sid in services or did not in devices:
        print("Duplicate service ID or unknown device.")
        return
    if devices[did]["customer_id"] not in customers:
        print("Device has no registered customer.")
        return
    reported = get_date("Reported date")
    if reported < devices[did]["purchase_date"] or reported > today:
        print("Reported date must be between purchase date and today.")
        return
    services[sid] = {
        "device_id": did, "reported_date": reported,
        "fault": required("Fault: "),
        "priority": choose("Priority (Low/Medium/High): ", ["Low", "Medium", "High"]),
        "status": "Received", "diagnosis": "", "technician_id": "",
        "estimate": 0, "expected_date": "", "approval": "Pending",
        "labour": 0, "completed_date": ""
    }
    save_update(sid)

def diagnose(sid):
    s = services[sid]
    if s["status"] not in ["Received", "Diagnosed"]:
        print("Repair has already started or is closed.")
        return
    if s["device_id"] not in devices:
        print("Device record missing.")
        return
    kind = devices[s["device_id"]]["type"].lower().strip()
    matching = []
    for tid in technicians:
        t = technicians[tid]
        skills = t["specialization"].lower().replace(",", " ").replace("/", " ")
        if t["available"].lower() == "yes" and kind in skills:
            show(tid, t)
            matching.append(tid)
    if not matching:
        print("No available technician for", kind)
        return
    tid = required("Choose technician ID: ").upper()
    if tid not in matching:
        print("Invalid technician.")
        return
    diagnosis = required("Diagnosis: ")
    estimate = number("Estimated cost: ")
    expected = get_date("Expected completion")
    if expected < s["reported_date"]:
        print("Expected date cannot be before reported date.")
        return
    s["technician_id"] = tid
    s["diagnosis"] = diagnosis
    s["estimate"] = estimate
    s["expected_date"] = expected
    s["approval"] = "Pending"
    s["status"] = "Diagnosed"
    save_update(sid)

def cancel(sid):
    for u in usage[:]:
        if u["service_id"] == sid:
            parts[u["part_id"]]["quantity"] += u["quantity"]
            usage.remove(u)
    services[sid]["status"] = "Cancelled"

def approve(sid):
    s = services[sid]
    if s["status"] != "Diagnosed":
        print("Diagnose the device first.")
        return
    print("Estimated cost: Rs", s["estimate"])
    answer = choose("Approve? (Yes/No): ", ["Yes", "No"])
    if answer == "Yes":
        s["approval"] = "Approved"
    else:
        s["approval"] = "Rejected"
        cancel(sid)
    save_update(sid)

def use_part(sid):
    s = services[sid]
    if not pending(s) or s["approval"] != "Approved":
        print("An open, approved service is required.")
        return
    for pid in parts:
        show(pid, parts[pid])
    pid = required("Part ID: ").upper()
    if pid not in parts:
        print("Part not found.")
        return
    quantity = number("Quantity used: ")
    if quantity == 0 or quantity > parts[pid]["quantity"]:
        print("Invalid quantity or insufficient stock.")
        return
    parts[pid]["quantity"] -= quantity
    usage.append({"service_id": sid, "part_id": pid,
                  "quantity": quantity, "price": parts[pid]["price"]})
    save_data()

def change_status(sid):
    s = services[sid]
    status = choose("Awaiting Parts/In Progress/Completed/Delivered/Cancelled: ",
                    ["Awaiting Parts", "In Progress", "Completed", "Delivered", "Cancelled"])
    if status == "Delivered" and s["status"] == "Completed":
        s["status"] = status
    elif not pending(s) or status == "Delivered":
        print("Invalid status change.")
        return
    elif status == "Cancelled":
        cancel(sid)
    elif s["approval"] != "Approved" or not s["diagnosis"] or s["technician_id"] not in technicians:
        print("Diagnosis, technician and approval are required.")
        return
    else:
        if status == "Completed":
            if today < s["reported_date"]:
                print("Completion cannot be before reported date.")
                return
            s["labour"] = number("Labour charge: ")
            s["completed_date"] = today
        s["status"] = status
    save_update(sid)

# ---------- BILLING (BASIC OOP) ----------
def part_cost(sid):
    total = 0
    for u in usage:
        if u["service_id"] == sid:
            total += u["price"] * u["quantity"]
    return total

class Bill:
    def __init__(self, labour, spare_cost):
        self.subtotal = labour + spare_cost
        self.tax = round(self.subtotal * 0.18, 2)
        self.total = self.subtotal + self.tax

def receipt(sid):
    s = services[sid]
    if not completed(s):
        print("Complete the repair before generating its final bill.")
        return
    d = devices[s["device_id"]]
    print("\n--- SERVICE RECEIPT ---")
    show(d["customer_id"], customers[d["customer_id"]])
    show(s["device_id"], d)
    show(sid, s)
    print("Technician:", technicians[s["technician_id"]]["name"])
    for u in usage:
        if u["service_id"] == sid:
            print(parts[u["part_id"]]["name"], "x", u["quantity"], "@ Rs", u["price"])
    bill = Bill(s["labour"], part_cost(sid))
    print("Labour: Rs", s["labour"], "| Parts: Rs", part_cost(sid))
    print("Tax (18%): Rs", bill.tax, "| Total: Rs", bill.total)

def service_menu():
    while True:
        print("\n1. New service  2. Diagnose  3. Approval  4. Use part")
        print("5. Change status  6. Receipt  7. Display services  0. Back")
        choice = input("Choice: ")
        if choice == "0":
            return
        if choice == "1":
            new_service()
        elif choice == "7":
            for sid in services:
                show(sid, services[sid])
        elif choice in ["2", "3", "4", "5", "6"]:
            sid = required("Service ID: ").upper()
            if sid not in services:
                print("Service not found.")
            elif choice == "2":
                diagnose(sid)
            elif choice == "3":
                approve(sid)
            elif choice == "4":
                use_part(sid)
            elif choice == "5":
                change_status(sid)
            else:
                receipt(sid)
        else:
            print("Invalid choice.")

# ---------- ANALYTICS AND REPORTS ----------
def count_add(data, key, value):
    data[key] = data.get(key, 0) + value

def highest(data):
    if not data:
        print("No data")
        return
    for key in data:
        if data[key] == max(data.values()):
            print(key, ":", data[key])

def average(data):
    for key in data:
        print(key, ":", round(sum(data[key]) / len(data[key]), 2))

def parts_used():
    counts = {}
    for u in usage:
        count_add(counts, u["part_id"], u["quantity"])
    return counts

def summary():
    # Demonstrates filter and lambda.
    done = list(filter(completed, services.values()))
    waiting = list(filter(pending, services.values()))
    labour = sum(map(lambda s: s["labour"], done))
    sales = 0
    for sid in services:
        if completed(services[sid]):
            sales += part_cost(sid)
    print("Received:", len(services), "| Completed:", len(done))
    print("Pending:", len(waiting), "| Cancelled:", len(services)-len(done)-len(waiting))
    print("Parts used:", sum(parts_used().values()))
    print("Labour revenue: Rs", labour, "| Spare-part revenue: Rs", sales)
    print("Total before tax: Rs", labour + sales)

def analytics():
    faults, kinds, best, times, costs = {}, {}, {}, {}, {}
    summary()
    print("\nOverdue services:")
    for sid in services:
        s = services[sid]
        if s["status"] != "Cancelled" and s["expected_date"]:
            end = s["completed_date"] or today
            if end > s["expected_date"]:
                print(sid, s["status"])
        if s["device_id"] not in devices:
            continue
        d = devices[s["device_id"]]
        kind = d["type"].title()
        count_add(faults, s["fault"].lower(), 1)
        count_add(kinds, kind, 1)
        if completed(s):
            count_add(best, s["technician_id"], 1)
            days = day_number(s["completed_date"]) - day_number(s["reported_date"])
            if kind not in times:
                times[kind] = []
            times[kind].append(days)
            cost = s["labour"] + part_cost(sid)
            group = kind + " / " + d["brand"].title()
            if group not in costs:
                costs[group] = []
            costs[group].append(cost)
    print("\nMost common fault:")
    highest(faults)
    print("Most common device:")
    highest(kinds)
    print("Top technician ID:")
    highest(best)
    print("Turnaround (days) by type:")
    average(times)
    print("Average repair cost (before tax) by type and brand:")
    average(costs)
    print("Most used part ID:")
    highest(parts_used())
    print("Low stock:")
    for pid in parts:
        if parts[pid]["quantity"] <= parts[pid]["reorder_level"]:
            print(pid, parts[pid]["name"], parts[pid]["quantity"])

def reports():
    while True:
        print("\n1. Customer history  2. Device history  3. Technician workload")
        print("4. Pending repairs  5. Parts consumption  6. Revenue  7. Summary  0. Back")
        choice = input("Choice: ")
        if choice == "0":
            return
        elif choice in ["1", "2"]:
            key = required("Customer/Device ID: ").upper()
            for sid in services:
                s = services[sid]
                did = s["device_id"]
                if did in devices:
                    if (choice == "1" and devices[did]["customer_id"] == key) or (choice == "2" and did == key):
                        show(sid, s)
        elif choice == "3":
            for tid in technicians:
                waiting, done = 0, 0
                for s in services.values():
                    if s["technician_id"] == tid:
                        if completed(s):
                            done += 1
                        elif pending(s):
                            waiting += 1
                print(tid, technicians[tid]["name"], "| Pending:", waiting, "| Completed:", done)
        elif choice == "4":
            for sid in services:
                if pending(services[sid]):
                    show(sid, services[sid])
        elif choice == "5":
            for pid, quantity in parts_used().items():
                print(pid, parts[pid]["name"], "Quantity:", quantity)
        elif choice == "6":
            for sid in services:
                if completed(services[sid]):
                    bill = Bill(services[sid]["labour"], part_cost(sid))
                    print(sid, "Bill: Rs", bill.total)
            summary()
        elif choice == "7":
            summary()
        else:
            print("Invalid choice.")

# ---------- MAIN PROGRAM ----------
def main():
    global today
    try:
        load_data()
    except (ValueError, OSError, KeyError, TypeError) as error:
        print("Error loading files:", error)
        return
    today = get_date("Enter today's date")
    while True:
        print("\n========== REPAIRTRACK ==========")
        print("1. Customers    2. Devices    3. Technicians    4. Spare parts")
        print("5. Service and repair    6. Analytics    7. Reports    0. Exit")
        choice = input("Choice: ")
        try:
            if choice in ["1", "2", "3", "4"]:
                record_menu(list(tables)[int(choice)-1])
            elif choice == "5":
                service_menu()
            elif choice == "6":
                analytics()
            elif choice == "7":
                reports()
            elif choice == "0":
                print("Goodbye!")
                break
            else:
                print("Invalid choice.")
        except (OSError, KeyError, ValueError, TypeError) as error:
            print("Check saved records:", error)
main()
