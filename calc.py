import tkinter as tk
from tkinter import messagebox
import math

class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Calculator")
        self.root.geometry("380x700")
        self.root.resizable(True, True) # Allow window resizing so all buttons fit

        # Colors for Light Theme
        self.LIGHT_THEME = {
            "bg": "#f0f0f0",
            "fg": "#000000",
            "btn_bg": "#ffffff",
            "btn_fg": "#000000",
            "btn_hover": "#e0e0e0",
            "operator_bg": "#ff9800",
            "operator_fg": "#ffffff",
            "operator_hover": "#f57c00",
            "equal_bg": "#4caf50",
            "equal_fg": "#ffffff",
            "equal_hover": "#388e3c",
            "clear_bg": "#f44336",
            "clear_fg": "#ffffff",
            "clear_hover": "#d32f2f",
            "memory_bg": "#9c27b0",
            "memory_fg": "#ffffff",
            "memory_hover": "#7b1fa2",
            "display_bg": "#e0e0e0",
            "history_fg": "#757575"
        }

        # Colors for Dark Theme
        self.DARK_THEME = {
            "bg": "#212121",
            "fg": "#ffffff",
            "btn_bg": "#424242",
            "btn_fg": "#ffffff",
            "btn_hover": "#616161",
            "operator_bg": "#ff9800",
            "operator_fg": "#ffffff",
            "operator_hover": "#f57c00",
            "equal_bg": "#4caf50",
            "equal_fg": "#ffffff",
            "equal_hover": "#388e3c",
            "clear_bg": "#f44336",
            "clear_fg": "#ffffff",
            "clear_hover": "#d32f2f",
            "memory_bg": "#9c27b0",
            "memory_fg": "#ffffff",
            "memory_hover": "#7b1fa2",
            "display_bg": "#000000",
            "history_fg": "#bdbdbd"
        }

        # Set default theme
        self.current_theme = self.DARK_THEME
        self.root.configure(bg=self.current_theme["bg"])
        
        # Calculation variables
        self.expression = ""
        self.history = ""
        self.memory = 0.0
        self.calculated = False # Flag to track if we just calculated a result
        
        self.create_menu()
        self.create_widgets()
        self.bind_keys()
        
    def create_menu(self):
        """Creates the top menu bar with options for theme and about."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        options_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Options", menu=options_menu)
        options_menu.add_command(label="Toggle Theme", command=self.toggle_theme)
        options_menu.add_separator()
        options_menu.add_command(label="About", command=self.show_about)

    def create_widgets(self):
        """Creates all GUI elements: frames, display, and buttons."""
        # --- Display Frame ---
        self.display_frame = tk.Frame(self.root, bg=self.current_theme["display_bg"])
        self.display_frame.pack(expand=False, fill="both", padx=10, pady=10)

        # History Label
        self.history_label = tk.Label(self.display_frame, text=self.history, anchor="e", 
                                      bg=self.current_theme["display_bg"], fg=self.current_theme["history_fg"], 
                                      font=("Arial", 12))
        self.history_label.pack(expand=True, fill="both", padx=5, pady=(5, 0))

        # Main Display Entry
        self.display_var = tk.StringVar()
        self.display_var.set("0")
        self.display_entry = tk.Entry(self.display_frame, textvariable=self.display_var, 
                                      font=("Arial", 28, "bold"), bg=self.current_theme["display_bg"], 
                                      fg=self.current_theme["fg"], bd=0, justify="right")
        self.display_entry.pack(expand=True, fill="both", padx=5, pady=(0, 5))
        # Disable editing through keyboard directly on Entry to manage it through key binding
        self.display_entry.bind("<Key>", lambda e: "break")

        # --- Buttons Frame ---
        self.buttons_frame = tk.Frame(self.root, bg=self.current_theme["bg"])
        self.buttons_frame.pack(expand=True, fill="both", padx=10, pady=(0, 10))

        # Button Layout Grid
        buttons = [
            ('MC', 0, 0), ('MR', 0, 1), ('M+', 0, 2), ('M-', 0, 3),
            ('C', 1, 0), ('⌫', 1, 1), ('%', 1, 2), ('/', 1, 3),
            ('7', 2, 0), ('8', 2, 1), ('9', 2, 2), ('*', 2, 3),
            ('4', 3, 0), ('5', 3, 1), ('6', 3, 2), ('-', 3, 3),
            ('1', 4, 0), ('2', 4, 1), ('3', 4, 2), ('+', 4, 3),
            ('+/-', 5, 0),('0', 5, 1), ('.', 5, 2), ('=', 5, 3),
            ('√', 6, 0), ('^', 6, 1), ('sin', 6, 2), ('cos', 6, 3)
        ]

        self.button_widgets = []
        for (text, row, col) in buttons:
            btn = self.create_button(text, row, col)
            self.button_widgets.append(btn)
            
        # Configure grid weights so buttons expand to fill space
        for i in range(7):
            self.buttons_frame.rowconfigure(i, weight=1)
        for i in range(4):
            self.buttons_frame.columnconfigure(i, weight=1)

    def create_button(self, text, row, col):
        """Helper to create and place a styled button."""
        bg, fg, hover_bg = self.get_button_colors(text)

        btn = tk.Button(self.buttons_frame, text=text, font=("Arial", 14, "bold"), 
                        bg=bg, fg=fg, bd=0, relief="flat",
                        command=lambda t=text: self.on_button_click(t))
        btn.grid(row=row, column=col, sticky="nsew", padx=2, pady=2)
        
        # Hover effects
        btn.bind("<Enter>", lambda e, b=btn, h=hover_bg: b.configure(bg=h))
        btn.bind("<Leave>", lambda e, b=btn, c=bg: b.configure(bg=c))
        
        # Store metadata for theme toggling
        btn.metadata = {"type": text}
        return btn

    def get_button_colors(self, text):
        """Returns background, foreground, and hover colors based on button type."""
        if text in ['/', '*', '-', '+', '%', '^']:
            return self.current_theme["operator_bg"], self.current_theme["operator_fg"], self.current_theme["operator_hover"]
        elif text == '=':
            return self.current_theme["equal_bg"], self.current_theme["equal_fg"], self.current_theme["equal_hover"]
        elif text in ['C', '⌫']:
            return self.current_theme["clear_bg"], self.current_theme["clear_fg"], self.current_theme["clear_hover"]
        elif text in ['MC', 'MR', 'M+', 'M-']:
            return self.current_theme["memory_bg"], self.current_theme["memory_fg"], self.current_theme["memory_hover"]
        else:
            return self.current_theme["btn_bg"], self.current_theme["btn_fg"], self.current_theme["btn_hover"]

    def toggle_theme(self):
        """Switches between dark and light themes."""
        if self.current_theme == self.DARK_THEME:
            self.current_theme = self.LIGHT_THEME
        else:
            self.current_theme = self.DARK_THEME
            
        # Update main backgrounds
        self.root.configure(bg=self.current_theme["bg"])
        self.display_frame.configure(bg=self.current_theme["display_bg"])
        self.history_label.configure(bg=self.current_theme["display_bg"], fg=self.current_theme["history_fg"])
        self.display_entry.configure(bg=self.current_theme["display_bg"], fg=self.current_theme["fg"])
        self.buttons_frame.configure(bg=self.current_theme["bg"])
        
        # Update button colors
        for btn in self.button_widgets:
            text = btn.metadata["type"]
            bg, fg, hover_bg = self.get_button_colors(text)
                
            btn.configure(bg=bg, fg=fg)
            # Rebind hover events with new colors
            btn.bind("<Enter>", lambda e, b=btn, h=hover_bg: b.configure(bg=h))
            btn.bind("<Leave>", lambda e, b=btn, c=bg: b.configure(bg=c))

    def on_button_click(self, char):
        """Handles button clicks and redirects to logic based on input."""
        # Handle clear commands
        if char == 'C':
            self.expression = ""
            self.display_var.set("0")
            self.calculated = False
        elif char == '⌫':
            if self.calculated:
                self.expression = ""
                self.display_var.set("0")
                self.calculated = False
            else:
                self.expression = self.expression[:-1]
                self.display_var.set(self.expression if self.expression else "0")
                
        # Handle equals
        elif char == '=':
            self.calculate()
            
        # Handle special math functions
        elif char == '√':
            self.calculate_unary(math.sqrt, "√")
        elif char == 'sin':
            self.calculate_unary(lambda x: math.sin(math.radians(x)), "sin")
        elif char == 'cos':
            self.calculate_unary(lambda x: math.cos(math.radians(x)), "cos")
            
        # Handle operators and modifiers
        elif char == '^':
            if self.calculated:
                self.calculated = False
            self.expression += '**'
            self.display_var.set(self.expression.replace('**', '^'))
        elif char == '+/-':
            self.toggle_sign()
            
        # Handle memory buttons
        elif char == 'MC':
            self.memory = 0.0
            self.history_label.config(text="Memory Cleared")
        elif char == 'MR':
            if self.calculated:
                self.expression = str(self.memory)
                self.calculated = False
            else:
                self.expression += str(self.memory)
            self.display_var.set(self.expression.replace('**', '^'))
        elif char == 'M+':
            try:
                # Add current display value to memory
                val = eval(self.expression.replace('%', '/100').replace('^', '**'), {"__builtins__": None}, {})
                self.memory += float(val)
                self.history_label.config(text=f"M+ (Memory: {self.memory})")
            except Exception:
                pass
        elif char == 'M-':
            try:
                # Subtract current display value from memory
                val = eval(self.expression.replace('%', '/100').replace('^', '**'), {"__builtins__": None}, {})
                self.memory -= float(val)
                self.history_label.config(text=f"M- (Memory: {self.memory})")
            except Exception:
                pass
                
        # Handle digits, decimal, standard operators
        else:
            if self.calculated:
                if char.isdigit() or char == '.':
                    self.expression = str(char) # Start new number
                else:
                    self.expression += str(char) # Continue with result
                self.calculated = False
            else:
                self.expression += str(char)
            self.display_var.set(self.expression.replace('**', '^'))

    def calculate_unary(self, func, symbol):
        """Applies a mathematical function (e.g. sin, cos, sqrt) to the current value."""
        try:
            # We evaluate the expression first in case it's e.g., '5+4' before clicking 'sqrt'
            if not self.expression:
                val = 0.0
            else:
                calc_expr = self.expression.replace('%', '/100').replace('^', '**')
                val = eval(calc_expr, {"__builtins__": None}, {})
                
            result = func(val)
            
            # Format nicely
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            elif isinstance(result, float):
                result = round(result, 8) # Avoid precision issues like 0.000000000001
                
            self.history = f"{symbol}({val}) = {result}"
            self.history_label.config(text=self.history)
            
            self.expression = str(result)
            self.display_var.set(self.expression)
            self.calculated = True
        except ValueError:
            self.display_var.set("Math Error")
            self.expression = ""
            self.calculated = True
        except Exception:
            self.display_var.set("Error")
            self.expression = ""
            self.calculated = True

    def toggle_sign(self):
        """Toggles the sign (positive/negative) of the current expression value."""
        try:
            if not self.expression:
                self.expression = "-"
            elif self.expression.startswith("-"):
                self.expression = self.expression[1:]
            else:
                self.expression = "-" + self.expression
            self.display_var.set(self.expression.replace('**', '^'))
        except Exception:
            pass

    def calculate(self):
        """Evaluates the mathematical expression and updates display."""
        try:
            if not self.expression:
                return
                
            # Replace percentage and power operators with python equivalents
            calc_expr = self.expression.replace('%', '/100').replace('^', '**')
            
            # Evaluate using eval, safely by avoiding builtins
            result = eval(calc_expr, {"__builtins__": None}, {})
            
            # Format result to remove trailing .0 and handle long floats
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            elif isinstance(result, float):
                result = round(result, 8)
                
            # Update History
            self.history = f"{self.expression.replace('**', '^')} = {result}"
            self.history_label.config(text=self.history)
            
            # Update Display
            self.expression = str(result)
            self.display_var.set(self.expression)
            self.calculated = True
            
        except ZeroDivisionError:
            self.display_var.set("Div by Zero")
            self.expression = ""
            self.calculated = True
        except Exception:
            self.display_var.set("Syntax Error")
            self.expression = ""
            self.calculated = True

    def bind_keys(self):
        """Binds keyboard keys to calculator actions."""
        self.root.bind('<Key>', self.on_key_press)
        self.root.bind('<Return>', lambda e: self.on_button_click('='))
        self.root.bind('<BackSpace>', lambda e: self.on_button_click('⌫'))
        self.root.bind('<Escape>', lambda e: self.on_button_click('C'))

    def on_key_press(self, event):
        """Filters key presses and triggers corresponding button clicks."""
        valid_chars = '0123456789+-*/.%^'
        if event.char in valid_chars:
            self.on_button_click(event.char)

    def show_about(self):
        """Displays the 'About' messagebox."""
        messagebox.showinfo(
            "About", 
            "Intermediate Calculator\n\n"
            "Features:\n"
            "- Standard Arithmetic\n"
            "- Scientific Functions (sin, cos, √)\n"
            "- Memory Operations (M+, M-, MR, MC)\n"
            "- Dark / Light Mode\n"
            "- Keyboard Support\n\n"
            "Built with Python and Tkinter."
        )

if __name__ == "__main__":
    root = tk.Tk()
    app = Calculator(root)
    root.mainloop()
