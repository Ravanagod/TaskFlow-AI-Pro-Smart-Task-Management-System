import json
import os
from datetime import datetime

import pandas as pd

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress
from rich.align import Align

console = Console()

TASKS_FILE = "tasks.json"
USERS_FILE = "users.json"
LOG_FILE = "activity_log.json"




def banner():

    console.print(
        """
[bold cyan]

████████╗ █████╗ ███████╗██╗  ██╗
╚══██╔══╝██╔══██╗██╔════╝██║ ██╔╝
   ██║   ███████║███████╗█████╔╝
   ██║   ██╔══██║╚════██║██╔═██╗
   ██║   ██║  ██║███████║██║  ██╗
   ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝

███████╗██╗      ██████╗ ██╗    ██╗
██╔════╝██║     ██╔═══██╗██║    ██║
█████╗  ██║     ██║   ██║██║ █╗ ██║
██╔══╝  ██║     ██║   ██║██║███╗██║
██║     ███████╗╚██████╔╝╚███╔███╔╝
╚═╝     ╚══════╝ ╚═════╝  ╚══╝╚══╝

        TASKFLOW AI PRO
[/bold cyan]
"""
    )




def load_tasks():

    if not os.path.exists(TASKS_FILE):
        return []

    try:
        with open(TASKS_FILE, "r") as file:
            return json.load(file)

    except:
        return []




def save_tasks(tasks):

    with open(TASKS_FILE, "w") as file:
        json.dump(tasks, file, indent=4)




def load_users():

    if not os.path.exists(USERS_FILE):
        return []

    try:
        with open(USERS_FILE, "r") as file:
            return json.load(file)

    except:
        return []




def save_users(users):

    with open(USERS_FILE, "w") as file:
        json.dump(users, file, indent=4)




def next_id(tasks):

    if not tasks:
        return 1

    return max(task["id"] for task in tasks) + 1




def log_activity(action):

    if not os.path.exists(LOG_FILE):

        with open(LOG_FILE, "w") as file:
            json.dump([], file)

    try:

        with open(LOG_FILE, "r") as file:
            logs = json.load(file)

    except:
        logs = []

    logs.append(
        {
            "action": action,
            "timestamp": str(datetime.now())
        }
    )

    with open(LOG_FILE, "w") as file:
        json.dump(logs, file, indent=4)




def validate_password(password):

    if len(password) < 6:
        return False

    return True




def register():

    console.print(
        "\n[bold green]USER REGISTRATION[/bold green]"
    )

    users = load_users()

    username = input("Username: ").strip()

    for user in users:

        if user["username"] == username:

            console.print(
                "[red]Username already exists[/red]"
            )

            return

    password = input("Password: ").strip()

    if not validate_password(password):

        console.print(
            "[red]Password must be at least 6 characters[/red]"
        )

        return

    users.append(
        {
            "username": username,
            "password": password,
            "created_at": str(datetime.now())
        }
    )

    save_users(users)

    log_activity(
        f"New user registered: {username}"
    )

    console.print(
        "[green]Registration Successful![/green]"
    )




def login():

    console.print(
        "\n[bold cyan]LOGIN[/bold cyan]"
    )

    users = load_users()

    username = input("Username: ").strip()
    password = input("Password: ").strip()

    for user in users:

        if (
            user["username"] == username
            and user["password"] == password
        ):

            log_activity(
                f"User logged in: {username}"
            )

            console.print(
                f"[green]Welcome {username}![/green]"
            )

            return username

    console.print(
        "[red]Invalid Username or Password[/red]"
    )

    return None




def authentication():

    while True:

        banner()

        console.print(
            "\n[bold yellow]AUTH MENU[/bold yellow]"
        )

        print("1. Login")
        print("2. Register")
        print("3. Exit")

        choice = input(
            "\nEnter Choice: "
        )

        if choice == "1":

            user = login()

            if user:
                return user

        elif choice == "2":

            register()

        elif choice == "3":

            console.print(
                "[red]Exiting Application[/red]"
            )

            exit()

        else:

            console.print(
                "[red]Invalid Choice[/red]"
            )


def add_task(tasks, current_user):

    console.print(
        "\n[bold cyan]ADD NEW TASK[/bold cyan]"
    )

    title = input("Title: ").strip()
    description = input("Description: ").strip()

    priority = input(
        "Priority (High/Medium/Low): "
    ).strip().title()

    category = input("Category: ").strip()

    due_date = input(
        "Due Date (YYYY-MM-DD): "
    ).strip()

    try:

        datetime.strptime(
            due_date,
            "%Y-%m-%d"
        )

    except ValueError:

        console.print(
            "[red]Invalid Date Format[/red]"
        )

        return

    task = {
        "id": next_id(tasks),
        "title": title,
        "description": description,
        "priority": priority,
        "category": category,
        "due_date": due_date,
        "completed": False,
        "created_by": current_user,
        "created_at": str(datetime.now())
    }

    tasks.append(task)

    save_tasks(tasks)

    log_activity(
        f"{current_user} added task: {title}"
    )

    console.print(
        "[green]Task Added Successfully![/green]"
    )


def priority_color(priority):

    if priority == "High":
        return "[red]High[/red]"

    elif priority == "Medium":
        return "[yellow]Medium[/yellow]"

    elif priority == "Low":
        return "[green]Low[/green]"

    return priority


def view_tasks(tasks):

    if not tasks:

        console.print(
            "[red]No Tasks Found[/red]"
        )

        return

    table = Table(
        title="TASKFLOW AI TASKS"
    )

    table.add_column("ID")
    table.add_column("Title")
    table.add_column("Priority")
    table.add_column("Category")
    table.add_column("Due Date")
    table.add_column("Status")

    today = datetime.today().date()

    for task in tasks:

        status = "[yellow]Pending[/yellow]"

        if task["completed"]:
            status = "[green]Done[/green]"

        try:

            due = datetime.strptime(
                task["due_date"],
                "%Y-%m-%d"
            ).date()

            if (
                due < today
                and not task["completed"]
            ):
                status = "[red]OVERDUE[/red]"

        except:
            pass

        table.add_row(
            str(task["id"]),
            task["title"],
            priority_color(
                task["priority"]
            ),
            task["category"],
            task["due_date"],
            status
        )

    console.print(table)


def complete_task(
    tasks,
    current_user
):

    try:

        task_id = int(
            input("Task ID: ")
        )

    except:

        console.print(
            "[red]Invalid ID[/red]"
        )

        return

    for task in tasks:

        if task["id"] == task_id:

            task["completed"] = True

            save_tasks(tasks)

            log_activity(
                f"{current_user} completed task {task_id}"
            )

            console.print(
                "[green]Task Completed[/green]"
            )

            return

    console.print(
        "[red]Task Not Found[/red]"
    )


def delete_task(
    tasks,
    current_user
):

    try:

        task_id = int(
            input("Task ID: ")
        )

    except:

        console.print(
            "[red]Invalid ID[/red]"
        )

        return

    for task in tasks:

        if task["id"] == task_id:

            tasks.remove(task)

            save_tasks(tasks)

            log_activity(
                f"{current_user} deleted task {task_id}"
            )

            console.print(
                "[red]Task Deleted[/red]"
            )

            return

    console.print(
        "[red]Task Not Found[/red]"
    )


def badge_system(tasks):

    completed = len(
        [t for t in tasks if t["completed"]]
    )

    if completed >= 20:
        return "🏆 Productivity Master"

    elif completed >= 10:
        return "🥇 Task Champion"

    elif completed >= 5:
        return "🥈 Rising Star"

    return "🥉 Beginner"


def dashboard(tasks):

    total = len(tasks)

    completed = len(
        [t for t in tasks if t["completed"]]
    )

    pending = total - completed

    productivity = (
        completed / total * 100
        if total > 0
        else 0
    )

    console.print(
        Panel(
            f"""
📋 Total Tasks      : {total}

✅ Completed Tasks  : {completed}

⌛ Pending Tasks    : {pending}

📈 Productivity     : {productivity:.2f} %

🏅 Badge            : {badge_system(tasks)}
""",
            title="TASKFLOW DASHBOARD"
        )
    )

    with Progress() as progress:

        task = progress.add_task(
            "[cyan]Productivity Progress",
            total=100
        )

        progress.update(
            task,
            completed=productivity
        )



def search_tasks(tasks):

    keyword = input(
        "Enter Search Keyword: "
    ).lower()

    results = []

    for task in tasks:

        if (
                keyword in task["title"].lower()
                or keyword in task["category"].lower()
        ):
            results.append(task)

    if not results:
        console.print(
            "[red]No Matching Tasks Found[/red]"
        )

        return

    view_tasks(results)


def export_csv(tasks):

    os.makedirs(
        "exports",
        exist_ok=True
    )

    df = pd.DataFrame(tasks)

    df.to_csv(
        "exports/tasks.csv",
        index=False
    )

    console.print(
        "[green]CSV Export Successful[/green]"
    )

    console.print(
        "[cyan]Saved To exports/tasks.csv[/cyan]"
    )
if __name__ == "__main__":

    current_user = authentication()

    tasks = load_tasks()

    while True:

        console.print(
            "\n[bold magenta]TASKFLOW AI PRO[/bold magenta]"
        )

        print("1. Add Task")
        print("2. View Tasks")
        print("3. Complete Task")
        print("4. Delete Task")
        print("5. Dashboard")
        print("6. Search Task")
        print("7. Export CSV")
        print("8. Exit")

        choice = input(
            "\nEnter Choice: "
        )

        if choice == "1":

            add_task(
                tasks,
                current_user
            )

        elif choice == "2":

            view_tasks(tasks)

        elif choice == "3":

            complete_task(
                tasks,
                current_user
            )

        elif choice == "4":

            delete_task(
                tasks,
                current_user
            )


        elif choice == "5":

            dashboard(tasks)


        elif choice == "6":

            search_tasks(tasks)


        elif choice == "7":

            export_csv(tasks)


        elif choice == "8":

            break

        else:

            console.print(
                "[red]Invalid Choice[/red]"
            )