# calculator.py
import tkinter as tk
from tkinter import ttk, messagebox
import re

SAFE_EXPR_RE = re.compile(r'^[0-9+\-*/().\s]+$')

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python Calculator")
        self.resizable(False, False)
        self.geometry("320x420")
        self._create_widgets()
        self.expression = ""

    def _create_widgets(self):
        # Display
        self.display_var = tk.StringVar()
        display = ttk.Entry(self, textvariable=self.display_var, font=("Segoe UI", 20), justify="right")
        display.pack(fill="both", padx=8, pady=(10, 6), ipady=10)
        display.focus_set()

        # Button layout
        btns = [
            ["C", "←", "(", ")"],
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            ["±", "0", ".", "+"],
            ["=",],
        ]

        frame = ttk.Frame(self)
        frame.pack(expand=True, fill="both", padx=8, pady=8)

        for r, row in enumerate(btns):
            for c, label in enumerate(row):
                if label == "=":
                    btn = ttk.Button(frame, text=label, command=self._calculate)
                    btn.grid(row=r, column=c, columnspan=4, sticky="nsew", padx=4, pady=4)
                else:
                    btn = ttk.Button(frame, text=label, command=lambda l=label: self._on_button(l))
                    btn.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

        # Configure grid weights (4 columns)
        for i in range(4):
            frame.columnconfigure(i, weight=1)
        for i in range(len(btns)):
            frame.rowconfigure(i, weight=1)

        # Keyboard bindings
        self.bind_all("<Key>", self._on_key)

    def _on_button(self, label):
        if label == "C":
            self.expression = ""
            self._update_display()
        elif label == "←":
            self.expression = self.expression[:-1]
            self._update_display()
        elif label == "±":
            self._toggle_sign()
        else:
            self.expression += label
            self._update_display()

    def _on_key(self, event):
        k = event.keysym
        if k in ("Return", "KP_Enter"):
            self._calculate()
        elif k == "BackSpace":
            self.expression = self.expression[:-1]
            self._update_display()
        elif k == "Escape":
            self.expression = ""
            self._update_display()
        else:
            char = event.char
            if char and SAFE_EXPR_RE.match(char):
                # accept numbers, operators and parentheses and dot
                self.expression += char
                self._update_display()
            # ignore other keys

    def _toggle_sign(self):
        # Try to toggle sign of the last number in the expression
        expr = self.expression.rstrip()
        if not expr:
            return
        # Find last number using reverse scan
        i = len(expr) - 1
        while i >= 0 and (expr[i].isdigit() or expr[i] == '.'):
            i -= 1
        # i now at -1 or at an operator/paren
        last_num = expr[i+1:]
        if not last_num:
            return
        # Remove the last number and replace with negated version in parentheses
        prefix = expr[:i+1]
        if last_num.startswith("(-") and last_num.endswith(")"):
            # already negated, remove parentheses
            new_num = last_num[2:-1]
        else:
            new_num = f"(-{last_num})"
        self.expression = prefix + new_num
        self._update_display()

    def _update_display(self):
        self.display_var.set(self.expression)

    def _calculate(self):
        expr = self.expression.strip()
        if not expr:
            return
        # Security: allow only digits, operators, parentheses, dot and whitespace
        if not SAFE_EXPR_RE.match(expr):
            messagebox.showerror("Error", "Invalid characters in expression.")
            return
        try:
            # Evaluate safely using Python eval on a restricted expression
            # Replace accidental unicode operators if any
            expr_for_eval = expr.replace('×', '*').replace('÷', '/')
            # Evaluate
            result = eval(expr_for_eval, {"__builtins__": None}, {})
            # Format result: drop .0 for integers
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.expression = str(result)
            self._update_display()
        except Exception as e:
            messagebox.showerror("Error", f"Could not evaluate expression.\n{e}")

if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
