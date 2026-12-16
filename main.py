import os
os.environ['KIVY_GL_BACKEND'] = 'angle_sdl2'
os.environ['KIVY_WINDOW'] = 'sdl2'
from kivy.app import App
from kivy.uix.image import Image
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from datetime import datetime
import csv


# =========================
# BLUE & WHITE THEME
# =========================

BLUE = (0.12, 0.35, 0.75, 1)
DARK_BLUE = (0.06, 0.18, 0.42, 1)
LIGHT_BLUE = (0.91, 0.95, 1, 1)
WHITE = (1, 1, 1, 1)
TEXT_COLOR = (0.12, 0.16, 0.25, 1)
GREY = (0.45, 0.50, 0.60, 1)

Window.size = (480, 780)
Window.clearcolor = LIGHT_BLUE

APP = None


# =========================
# FILE FUNCTIONS
# =========================

def load():
    items = []

    try:
        with open("expenses.txt", "r") as f:
            for line in f:
                p = [x.strip() for x in line.split("|")]

                if len(p) >= 3:
                    try:
                        date_time = p[3] if len(p) > 3 else ""

                        items.append([
                            p[0],
                            p[1],
                            int(p[2]),
                            date_time
                        ])
                    except ValueError:
                        pass

    except FileNotFoundError:
        pass

    return items


def save(items):
    with open("expenses.txt", "w") as f:
        for e in items:
            f.write(
                f"{e[0]} | {e[1]} | {e[2]} | {e[3]}\n"
            )


def get_budget():
    try:
        with open("budget.txt", "r") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return None


def save_budget(amount):
    with open("budget.txt", "w") as f:
        f.write(str(amount))

def refresh_dashboard():
    if APP:
        APP.update_dashboard()

# ========================
# DESIGN HELPERS
# ========================

def make_button(text, color=BLUE):
    return Button(
        text=text, font_size=sp(16),
        bold=True,
        color=WHITE,
        background_normal="",
        background_down="",
        background_color=color,
        size_hint_y=None,
        height=dp(55)
    )

def make_input(hint, numeric=False):
    return TextInput(
        hint_text=hint,
        multiline=False,
        input_filter="int" if numeric else None,
        font_size=sp(16),
        foreground_color=TEXT_COLOR,
        cursor_color=BLUE,
        background_normal="",
        background_color=LIGHT_BLUE,
        padding=[dp(12), dp(14)],
        size_hint_y=None,
        height=dp(50)
    )

def make_popup(title, layout, height=0.65):
    return Popup(
        title=title,
        title_color=DARK_BLUE,
        title_size=sp(19),
        separator_color=BLUE,
        content=layout,
        size_hint=(0.90, height)
    )

def show_message(title, message):
    layout = BoxLayout(
        orientation="vertical",
        padding=dp(18),
        spacing=dp(12)
    )

    label = Label(
        text=message,
        color=(0, 0, 0, 1),
        font_size=sp(20),
        halign="center",
        valign="middle"
    )

    label.bind(
        size=lambda obj, value: setattr(obj, "text_size", value)
    )

    button = make_button("OK")
    layout.add_widget(label)
    layout.add_widget(button)

    popup = make_popup(title, layout, 0.42)
    button.bind(on_release=lambda x: popup.dismiss())
    popup.open()


# =========================
# ADD EXPENSE
# =========================


def add_expense(*args):

    layout = BoxLayout(
        orientation="vertical",
        padding=dp(15),
        spacing=dp(12)
    )

    name = make_input("Expense Name")
    category = make_input("Category")
    amount = make_input("Amount", True)
    button = make_button("Save Expense")

    for widget in [name, category, amount, button]:
        layout.add_widget(widget)

    popup = make_popup("Add Expense", layout, 0.58)

    def save_expense(instance):
        n = name.text.strip()
        c = category.text.strip()
        a = amount.text.strip()

        if not n or not c or not a:
            show_message("Warning", "Please fill all fields!")
            return

        try:
            value = int(a)
            if value <= 0:
                raise ValueError
        except ValueError:
            show_message("Error", "Enter a valid amount!")
            return

        expenses = load()
        date_time = datetime.now().strftime("%d-%m-%Y %H:%M")
        expenses.append([n, c, value, date_time])

        save(expenses)
        refresh_dashboard()
        popup.dismiss()
        show_message("Success", "Expense saved successfully!")

    button.bind(on_release=save_expense)
    popup.open()


# =========================
# VIEW EXPENSES
# =========================

def view_expenses(instance):
    expenses = load()

    if not expenses:
        show_message(
            "Expenses",
            "No expenses found!"
        )
        return

    layout = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(10)
    )

    result = TextInput(
        readonly=True,
        font_size=sp(15),
        foreground_color=TEXT_COLOR,
        background_color=LIGHT_BLUE
    )

    for i, e in enumerate(expenses, 1):
        result.text += (
            f"{i}. {e[0]}\n"
            f"Category: {e[1]}\n"
            f"Amount: Rs. {e[2]}\n"
            f"Date: {e[3]}\n"
            f"-------------------------\n"
        )

    close = make_button("Close")
    layout.add_widget(result)
    layout.add_widget(close)

    popup = make_popup("All Expenses", layout, 0.85)
    close.bind(on_release=lambda x:
               popup.dismiss())
    popup.open()


# =========================
# TOTAL EXPENSE
# =========================

def total_expense(instance):
    total = sum(
        e[2] for e in load()
    )

    show_message(
        "Total Expense",
        f"Total Expense: Rs. {total}"
    )


# =========================
# DELETE EXPENSE
# =========================

def delete_expense(instance):
    expenses = load()

    if not expenses:
        show_message(
            "Delete Expense",
            "No expenses found!"
        )
        return

    layout = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(10)
    )

    expense_list = TextInput(
        text="\n".join([
            f"{i + 1}. {e[0]} | {e[1]} | Rs. {e[2]}"
            for i, e in enumerate(expenses, 1)
        ]),
        readonly=True,
        font_size=sp(14),
        background_color=LIGHT_BLUE,
        foreground_color=TEXT_COLOR
    )

    number = make_input("Enter Expense Number", True)
    button = make_button("Delete Expense", DARK_BLUE)

    for widget in [expense_list, number, button]:
        layout.add_widget(widget)

    popup = make_popup("Delete Expense", layout, 0.8)

    def delete_selected(instance):
        try:
            index = int(number.text) - 1

            if 0 <= index < len(expenses):
                expenses.pop(index)
                save(expenses)
                refresh_dashboard()
                popup.dismiss()

                show_message(
                    "Success",
                    "Expense deleted successfully!"
                )
            else:
                show_message(
                    "Error",
                    "Invalid expense number!"
                )

        except ValueError:
            show_message(
                "Error",
                "Enter a valid number!"
            )

    button.bind(
        on_release=delete_selected
    )

    popup.open()


# =========================
# EDIT EXPENSE
# =========================

def edit_expense(instance):
    expenses = load()

    if not expenses:
        show_message(
            "Edit Expense",
            "No expenses found!"
        )
        return

    layout = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(8)
    )

    expense_list = TextInput(
        text="\n".join([
            f"{i}. {e[0]} | {e[1]} | Rs. {e[2]}"
            for i, e in enumerate(expenses, 1)
        ]),
        readonly=True,
        size_hint_y=0.35,
        font_size=sp(13)
    )

    number = make_input("Expense Number", True)
    name = make_input("New Name")
    category = make_input("New Category")
    amount = make_input("New Amount", True)
    button = make_button("Update Expense")

    for widget in [
        expense_list, number, name, category, amount, button
    ]:
        layout.add_widget(widget)

    popup = make_popup("Edit Expense", layout, 0.9)

    def update(instance):
        try:
            index = int(number.text) - 1
            value = int(amount.text)

            if (
                index < 0
                or index >= len(expenses)
                or not name.text.strip()
                or not category.text.strip()
                or value <= 0
            ):
                raise ValueError

            date_time = datetime.now().strftime(
                "%d-%m-%Y %H:%M"
            )

            expenses[index] = [
                name.text.strip(),
                category.text.strip(),
                value,
                date_time
            ]

            save(expenses)
            refresh_dashboard()
            popup.dismiss()

            show_message(
                "Success",
                "Expense updated successfully!"
            )

        except ValueError:
            show_message(
                "Error",
                "Please enter valid details!"
            )

    button.bind(on_release=update
    )
    popup.open()


# =========================
# SEARCH EXPENSE
# =========================

def search_expense(instance):
    layout = BoxLayout(
        orientation="vertical",
        padding=dp(12),
        spacing=dp(10)
    )

    search_input = make_input("Search Expense or Category")
    result = TextInput(
        readonly=True,
        font_size=sp(14),
        foreground_color=TEXT_COLOR
    )

    button = make_button("Search")

    for widget in [search_input, result, button]:
        layout.add_widget(widget)

    popup = make_popup("Search Expense", layout, 0.75)

    def search(instance):
        s = search_input.text.lower().strip()

        if not s:
            result.text = "Please enter something!"
            return

        found = []

        for e in load():
            if (
                s in e[0].lower()
                or s in e[1].lower()
            ):
                found.append(
                    f"{e[0]} | {e[1]} | Rs. {e[2]} | {e[3]}"
                )

        result.text = (
            "\n\n".join(found)
            if found else "No matching expense found!"
        )

    button.bind(on_release=search)
    popup.open()


# =========================
# CATEGORY TOTAL
# =========================

def category_total(instance):
    layout = BoxLayout(
        orientation="vertical",
        padding=dp(15),
        spacing=dp(12)
    )

    category = make_input("Enter Category")
    button = make_button("Calculate")

    layout.add_widget(category)
    layout.add_widget(button)

    popup = make_popup("Category Total", layout, 0.5)

    def calculate(instance):
        cat = category.text.lower().strip()

        if not cat:
            show_message(
                "Warning",
                "Please enter a category!"
            )
            return

        total = sum(
            e[2]
            for e in load()
            if e[1].lower() == cat
        )

        popup.dismiss()

        show_message(
            "Category Total",
            f"Category: {cat}\nTotal: Rs. {total}"
        )

    button.bind(
        on_release=calculate
    )

    popup.open()


# =========================
# MONTHLY EXPENSE
# =========================

def monthly_expense(instance):
    layout = BoxLayout(
        orientation="vertical",
        padding=dp(15),
        spacing=dp(12)
    )

    month = make_input("Enter Month (MM-YYYY or YYYY-MM)")
    button = make_button("Calculate")

    layout.add_widget(month)
    layout.add_widget(button)

    popup = make_popup("Monthly Expense", layout, 0.5)


    def calculate(instance):
        value = month.text.strip()

        try:
            if len(value) != 7:
                raise ValueError

            if value[4] == "-":
                value = value[5:7] + "-" + value[:4]
                datetime.strptime(value, "%m-%Y")

        except ValueError:

            show_message(
                "Error",
                "Enter month as MM-YYYY or YYYY-MM")
            return

        total = 0

        for e in load():
            try:
                date_value = datetime.strptime(
                    e[3][:10], "%d-%m-%Y"
                )

                if date_value.strftime("%m-%Y") == value:
                    total +=e[2]

            except ValueError:
                pass

        popup.dismiss()
        show_message(
            "Monthly Expense",
            f"Month: {value}\nTotal: Rs. {total}"
        )

    button.bind(on_release=calculate)
    popup.open()


# =========================
# HIGHEST EXPENSE
# =========================

def highest_expense(instance):
    expenses = load()

    if not expenses:
        show_message(
            "Highest Expense",
            "No expenses found!"
        )
        return

    e = max(
        expenses,
        key=lambda x: x[2]
    )

    show_message(
        "Highest Expense",
        f"Name: {e[0]}\n"
        f"Category: {e[1]}\n"
        f"Amount: Rs. {e[2]}\n"
        f"Date: {e[3]}"
    )


# =========================
# LOWEST EXPENSE
# =========================

def lowest_expense(instance):
    expenses = load()

    if not expenses:
        show_message(
            "Lowest Expense",
            "No expenses found!"
        )
        return

    e = min(
        expenses,
        key=lambda x: x[2]
    )

    show_message(
        "Lowest Expense",
        f"Name: {e[0]}\n"
        f"Category: {e[1]}\n"
        f"Amount: Rs. {e[2]}\n"
        f"Date: {e[3]}"
    )


# =========================
# SET MONTHLY BUDGET
# =========================

def set_monthly_budget(instance):
    layout = BoxLayout(
        orientation="vertical",
        padding=dp(15),
        spacing=dp(12)
    )

    budget_input = make_input("Enter Monthly Budget", True)
    button = make_button("Save Budget")

    layout.add_widget(budget_input)
    layout.add_widget(button)

    popup = make_popup("Set Monthly Budget", layout, 0.5)

    def save_budget_data(instance):
        try:
            amount = int(
                budget_input.text
            )

            if amount <= 0:
                raise ValueError

            save_budget(amount)
            refresh_dashboard()
            popup.dismiss()

            show_message(
                "Success",
                "Monthly budget saved!"
            )

        except ValueError:
            show_message(
                "Error",
                "Enter a valid budget!"
            )

    button.bind(
        on_release=save_budget_data
    )

    popup.open()


# =========================
# BUDGET STATUS
# =========================

def budget_status(instance):
    budget = get_budget()

    if budget is None:
        show_message(
            "Budget Status",
            "Please set your monthly budget first!"
        )
        return

    total = sum(
        e[2] for e in load()
    )

    remaining = budget - total

    if remaining >= 0:
        message = (
            f"Monthly Budget: Rs. {budget}\n"
            f"Total Expense: Rs. {total}\n"
            f"Remaining: Rs. {remaining}"
        )
    else:
        message = (
            f"Monthly Budget: Rs. {budget}\n"
            f"Total Expense: Rs. {total}\n"
            f"Exceeded By: Rs. {abs(remaining)}"
        )

    show_message(
        "Budget Status",
        message
    )


# =========================
# CATEGORY SUMMARY
# =========================

def category_summary(instance):
    expenses = load()

    if not expenses:
        show_message(
            "Category Summary",
            "No expenses found!"
        )
        return

    categories = {}

    for e in expenses:
        category = e[1]

        categories[category] = (
            categories.get(category, 0)
            + e[2]
        )

    result = ""

    for category, total in categories.items():
        result += (
            f"{category}: Rs. {total}\n"
        )

    show_message(
        "Category Summary",
        result
    )


# =========================
# EXPENSE COUNT
# =========================

def expense_count(instance):
    count = len(load())

    show_message(
        "Expense Count",
        f"Total Expenses: {count}"
    )


# =========================
# EXPORT CSV
# =========================

def export_csv(instance):
    expenses = load()

    if not expenses:
        show_message(
            "Export CSV",
            "No expenses found!"
        )
        return
    try:
        with open(
            "expenses_export.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as f: 
            writer = csv.writer(f)

            writer.writerow([
                "Name",
                "Category",
                "Amount",
                "Date/Time"
            ])

            writer.writerows(expenses)

        show_message(
            "Success",
            "Expenses exported to CSV!"
        )

    except OSError as error:
        show_message("Export Error", str(error))   


# =========================
# DASHBOARD CARD
# =========================

def create_card(title_text):
    card = BoxLayout(
        orientation="vertical",
        padding=dp(10),
        spacing=dp(5)
    )

    with card.canvas.before:
        Color(*WHITE)
        card.bg = RoundedRectangle(
            pos=card.pos,
            size=card.size,
            radius=[dp(15)]
        )

    def update_card(instance, value):
        card.bg.pos = card.pos
        card.bg.size = card.size

    card.bind(pos=update_card, size=update_card)

    title = Label(
        text=title_text,
        font_size=sp(13),
        color=DARK_BLUE,
        bold=True
    )

    value = Label(
        text="Rs. 0",
        font_size=sp(21),
        color=BLUE,
        bold=True
    )

    card. add_widget(title)
    card.add_widget(value)

    return card, value


# =========================
# MAIN APP
# =========================

class ExpenseTrackerApp(App):

    def build(self):
        global APP
        APP = self

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(12)
        )

        header  = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(75),
            padding=dp(8)
        )

        top_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(35),
            spacing=dp(5)
        )

        logo = Image(
            source="finora_logo.png",
            size_hint=(None, None),
            size=(dp(50), dp(50))
        )

        title = Label(
            text="FINORA",
            font_size=sp(25),
            bold=True,
            color=DARK_BLUE
        )

        subtitle = Label(
            text="Smart Money Management",
            font_size=sp(12),
            color=GREY
        )

        top_row.add_widget(logo)
        top_row.add_widget(title)
        header.add_widget(top_row)
        header.add_widget(subtitle)
        root.add_widget(header)

        cards = GridLayout(
            cols=2,
            spacing=dp(10),
            size_hint_y=None,
            height=dp(105)
        )

        total_card, self.total_label = create_card("TOTAL EXPENSE")
        budget_card, self.budget_label = create_card("MONTHLY BUDGET")

        cards.add_widget(total_card)
        cards.add_widget(budget_card)

        root.add_widget(cards)

        remaining_panel = BoxLayout(
            orientation="horizontal",
            padding=dp(12),
            size_hint_y=None,
            height=dp(55)
        )

        with remaining_panel.canvas.before:
            Color(*BLUE)
            remaining_panel.bg = RoundedRectangle(
                pos=remaining_panel.pos, size=remaining_panel.size, radius=[dp(12)]
            )

        remaining_panel.bind(
            pos=lambda obj, value: setattr(obj.bg, "pos", value),
            size=lambda obj, value: setattr(obj.bg, "size", value)
        )

        remaining_title = Label(
            text="REMAINING BUDGET",
            color=WHITE,
            bold=True,
            font_size=sp(13)
        )

        self.remaining_label = Label(
            text="--",
            color=WHITE,
            bold=True,
            font_size=sp(19)
        )

        remaining_panel.add_widget(remaining_title)
        remaining_panel.add_widget(self.remaining_label)

        root.add_widget(remaining_panel)

        section = Label(
            text="MANAGE YOUR EXPENSES",
            color=DARK_BLUE,
            bold=True,
            font_size=sp(16),
            size_hint_y=None,
            height=dp(35)
        )

        root.add_widget(section)

        scroll = ScrollView(size_hint=(1, 1))

        menu = GridLayout(
            cols=1,
            spacing=dp(9),
            padding=[dp(5), dp(5)],
            size_hint_y=None
        )

        menu.bind(
            minimum_height=menu.setter("height")
        )

        buttons = [
            ("+ Add Expense", add_expense),
            ("View Expenses", view_expenses),
            ("Total Expense", total_expense),
            ("Delete Expense", delete_expense),
            ("Edit Expense", edit_expense),
            ("Search Expense", search_expense),
            ("Category Total", category_total),
            ("Monthly Expense", monthly_expense),
            ("Highest Expense", highest_expense),
            ("Lowest Expense", lowest_expense),
            ("Set Monthly Budget", set_monthly_budget),
            ("Budget Status", budget_status),
            ("Category Summary", category_summary),
            ("Expense Count", expense_count),
            ("Export Expenses to CSV", export_csv)
        ]

        for button_text, function in buttons:
            button = make_button(button_text)

            button.bind(on_release=function)

            menu.add_widget(button)

        scroll.add_widget(menu)
        root.add_widget(scroll)
        self.update_dashboard( )

        return root

    def update_dashboard(self):
        expenses = load()
        total = sum(e[2] for e in expenses)
        budget = get_budget()

        self.total_label.text = f"Rs. {total}"

        if budget is None:
            self.budget_label.text = "Not Set"
            self.remaining_label.text = "--"

        else:
            self.budget_label.text = f"Rs. {budget}"
            self.remaining_label.text = (f"Rs. {budget - total}")


# ==========================
# RUN APP
# ==========================

if __name__ == "__main__":
    ExpenseTrackerApp().run()
