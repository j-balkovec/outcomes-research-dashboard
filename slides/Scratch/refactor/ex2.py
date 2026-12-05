EMPLOYEE_LEVELS = {
    "senior": 0.15,
    "mid": 0.1,
    "junior": 0.05,
}


class EmployeeManager:
    def __init__(self):
        self.employees = []
        self.logs = []
        self.bonus_rate = 0.10

    def check_if_valid(self, name, salary, years):
        if name == "":
            raise ValueError("Invalid name")
        if salary < 0:
            raise ValueError("Invalid salary")
        if years < 0:
            raise ValueError("Invalid years")

        for e in self.employees:
            if e["name"] == name:
                raise ValueError("Duplicate employee")

    def add_employee(self, name, department, salary, years):

        self.check_if_valid(name, salary, years)

        employee = {
            "name": name,
            "department": department,
            "salary": salary,
            "years": years,
            "active": True,
        }

        self.employees.append(employee)
        self.logs.append("Added " + name)

    def find_seniority(self, years):
        if years >= 10:
            return "senior"
        elif years >= 5:
            return "mid"
        else:
            return "junior"

    def calculate_bonus(self, years, salary):
        level = self.find_seniority(years)
        return salary * EMPLOYEE_LEVELS[level]

    def calculate_salary(self, years, salary):
        return salary + self.calculate_bonus(years, salary)

    def calculate_total_comp(self, e):
        return self.calculate_salary(e["years"], e["salary"])

    def calculate_payroll(self, department=None):
        salary = 0
        for i in range(len(self.employees)):
            e = self.employees[i]

            if e["active"] == True and (
                department != None or e["department"] == department
            ):
                salary = self.calculate_total_comp(e)
        return round(salary, 2)

    def give_bonus(self, name):
        found = False

        for e in self.employees:
            if e["name"] == name:
                found = True

                if e["active"] == False:
                    return False

                bonus = e["salary"] * self.bonus_rate
                e["salary"] = e["salary"] + bonus

                self.logs.append("Bonus " + name + ": " + str(round(bonus, 2)))
                return True

        if found == False:
            return False

    def promote_employee(self, name, new_department, increase):
        for e in self.employees:
            if e["name"] == name:
                if e["active"] == False:
                    return False

                if increase < 0:
                    raise ValueError("Invalid increase")

                e["salary"] = e["salary"] + increase
                e["department"] = new_department

                self.logs.append("Promoted " + name)
                return True

        return False

    def deactivate_employee(self, name):
        for e in self.employees:
            if e["name"] == name:
                if e["active"] == False:
                    return False

                e["active"] = False
                self.logs.append("Deactivated " + name)
                return True

        return False

    def get_report(self, department=None):
        report = []

        for e in self.employees:
            if department != None:
                if e["department"] != department:
                    continue

            if e["active"] == True:
                status = "Active"
            else:
                status = "Inactive"

            report.append(
                {
                    "name": e["name"],
                    "department": e["department"],
                    "salary": round(e["salary"], 2),
                    "years": e["years"],
                    "status": status,
                }
            )

        report.sort(key=lambda x: x["name"])
        return report

    def get_high_earners(self, threshold):
        result = []

        for e in self.employees:
            if e["salary"] >= threshold:
                if e["active"] == True:
                    result.append(e["name"])

        result.sort()
        return result

    def get_logs(self):
        return self.logs


def run_tests():
    manager = EmployeeManager()

    manager.add_employee("Alice", "IT", 50000, 6)
    manager.add_employee("Bob", "HR", 40000, 1)
    manager.add_employee("Charlie", "IT", 70000, 12)

    print(manager.calculate_payroll())
    assert manager.calculate_payroll() == 175000
    assert manager.calculate_payroll("IT") == 135000

    assert manager.give_bonus("Alice") is True
    assert manager.promote_employee("Bob", "IT", 5000) is True
    assert manager.deactivate_employee("Charlie") is True

    assert manager.calculate_payroll() == 105500

    assert manager.get_high_earners(50000) == ["Alice"]

    report = manager.get_report("IT")
    assert len(report) == 3
    assert report[0]["name"] == "Alice"
    assert report[1]["name"] == "Bob"
    assert report[2]["status"] == "Inactive"

    assert manager.give_bonus("Charlie") is False
    assert manager.promote_employee("Nobody", "HR", 1000) is False
    assert manager.deactivate_employee("Charlie") is False

    assert manager.get_logs() == [
        "Added Alice",
        "Added Bob",
        "Added Charlie",
        "Bonus Alice: 5000.0",
        "Promoted Bob",
        "Deactivated Charlie",
    ]

    try:
        manager.add_employee("Alice", "IT", 60000, 3)
        assert False, "Expected duplicate error"
    except ValueError:
        pass

    print("All tests passed!")


if __name__ == "__main__":
    run_tests()
