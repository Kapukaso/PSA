import tkinter as tk
from tkinter import ttk
import re
import math
import os
import string
import joblib

try:
    from zxcvbn import zxcvbn
except ImportError:
    zxcvbn = None

class PasswordChecker:
    def __init__(self, common_passwords_file='common_passwords.txt'):
        self.common_passwords = set()
        self.load_common_passwords(common_passwords_file)
        self.ml_model = None
        self.model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ml_model.joblib')
        self.load_ml_model()

    def load_ml_model(self):
        try:
            import train_ml_model
            if not os.path.exists(self.model_path):
                train_ml_model.train_and_save_model(self.model_path)
            self.ml_model = joblib.load(self.model_path)
        except Exception as e:
            print(f"Error loading ML model: {e}")

    def load_common_passwords(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                self.common_passwords = {line.strip() for line in f if line.strip()}
        except FileNotFoundError:
            pass # Handle gracefully if file is missing

    def check_password(self, password):
        if not password:
            return {"score": 0, "strength": "Empty", "time": "0 seconds", "suggestions": ["Enter a password"]}
            
        suggestions = []
        
        if password.lower() in self.common_passwords:
            return {
                "score": 0,
                "strength": "Very Weak (Compromised)",
                "time": "Instant",
                "suggestions": ["Password is in a common list of breached passwords. Change it immediately."]
            }
            
        zxcvbn_result = None
        zxcvbn_score = 0
        if zxcvbn:
            zxcvbn_result = zxcvbn(password)
            zxcvbn_score = zxcvbn_result['score']
            time_str = self.format_time(zxcvbn_result['guesses'] / 10_000_000_000)
            
            if zxcvbn_result['feedback']['warning']:
                suggestions.append(zxcvbn_result['feedback']['warning'])
            for sugg in zxcvbn_result['feedback']['suggestions']:
                if sugg not in suggestions:
                    suggestions.append(sugg)
        else:
            time_str = "Unknown (Install zxcvbn)"
            
        ml_score = None
        if self.ml_model:
            try:
                import train_ml_model
                features = train_ml_model.extract_features(password)
                ml_score = int(self.ml_model.predict([features])[0])
            except Exception as e:
                print(f"ML error: {e}")
                
        # Combine ML model and zxcvbn probability engine
        if ml_score is not None and zxcvbn_result is not None:
            final_score = min(ml_score, zxcvbn_score)
        elif zxcvbn_result is not None:
            final_score = zxcvbn_score
        elif ml_score is not None:
            final_score = ml_score
        else:
            final_score = 0
            
        if not suggestions:
            if len(password) < 8: suggestions.append("Increase length to at least 12 characters.")
            if not any(c.islower() for c in password): suggestions.append("Add lowercase letters.")
            if not any(c.isupper() for c in password): suggestions.append("Add uppercase letters.")
            if not any(c.isdigit() for c in password): suggestions.append("Add numbers.")
            if not any(c in string.punctuation for c in password): suggestions.append("Add special characters.")

        if final_score == 0:
            strength = "Weak"
        elif final_score == 1:
            strength = "Weak"
        elif final_score == 2:
            strength = "Moderate"
        elif final_score == 3:
            strength = "Strong"
        else:
            strength = "Very Strong"
            
        if strength == "Very Strong" and len(password) < 10:
            strength = "Strong"
            
        return {
            "score": final_score,
            "strength": strength,
            "time": time_str,
            "suggestions": suggestions
        }
        
    def format_time(self, seconds):
        if seconds < 1: return "Instant"
        if seconds < 60: return f"{int(seconds)} seconds"
        if seconds < 3600: return f"{int(seconds/60)} minutes"
        if seconds < 86400: return f"{int(seconds/3600)} hours"
        if seconds < 31536000: return f"{int(seconds/86400)} days"
        if seconds < 3153600000: return f"{int(seconds/31536000)} years"
        return "Centuries"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Password Strength Checker")
        self.geometry("600x500")
        self.configure(bg="#1e1e2e") # Dark mode background
        
        # Make it look a bit more modern
        try:
            self.attributes('-alpha', 0.98)
        except Exception:
            pass

        # Load checking logic
        base_dir = os.path.dirname(os.path.abspath(__file__))
        pwd_file = os.path.join(base_dir, 'common_passwords.txt')
        self.checker = PasswordChecker(pwd_file)
        
        self.create_widgets()
        
    def create_widgets(self):
        style = ttk.Style(self)
        if 'clam' in style.theme_names():
            style.theme_use('clam')
        
        # Configure dark mode styles
        style.configure('TFrame', background='#1e1e2e')
        style.configure('TLabel', background='#1e1e2e', foreground='#cdd6f4', font=('Segoe UI', 11))
        style.configure('Title.TLabel', font=('Segoe UI', 18, 'bold'), foreground='#89b4fa')
        style.configure('TEntry', fieldbackground='#313244', foreground='#cdd6f4', borderwidth=0, insertcolor='#cdd6f4')
        
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="🛡️ Password Security Dashboard", style='Title.TLabel')
        title_label.pack(pady=(0, 25))
        
        # Input section
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(input_frame, text="Enter Password:").pack(side=tk.LEFT, padx=(0, 10))
        
        self.password_var = tk.StringVar()
        self.password_var.trace_add('write', self.on_password_change)
        
        self.entry = ttk.Entry(input_frame, textvariable=self.password_var, show="*", font=('Segoe UI', 12))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.show_pwd_var = tk.BooleanVar()
        self.show_pwd_cb = tk.Checkbutton(
            input_frame, text="Show", variable=self.show_pwd_var, command=self.toggle_visibility,
            bg='#1e1e2e', fg='#cdd6f4', selectcolor='#313244', activebackground='#1e1e2e', activeforeground='#cdd6f4'
        )
        self.show_pwd_cb.pack(side=tk.LEFT, padx=10)
        
        # Results frame - Dashboard style
        self.results_frame = tk.Frame(main_frame, bg='#313244', bd=0, highlightthickness=1, highlightbackground='#45475a')
        self.results_frame.pack(fill=tk.BOTH, expand=True, pady=25)
        
        # Strength indicator
        strength_frame = tk.Frame(self.results_frame, bg='#313244')
        strength_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        self.strength_var = tk.StringVar(value="Strength: -")
        self.strength_label = tk.Label(strength_frame, textvariable=self.strength_var, font=('Segoe UI', 16, 'bold'), bg='#313244', fg='#cdd6f4')
        self.strength_label.pack(side=tk.LEFT)
        
        # Time indicator
        time_frame = tk.Frame(self.results_frame, bg='#313244')
        time_frame.pack(fill=tk.X, padx=20, pady=5)
        
        self.time_var = tk.StringVar(value="Estimated Time to Crack: -")
        self.time_label = tk.Label(time_frame, textvariable=self.time_var, font=('Segoe UI', 12), bg='#313244', fg='#a6adc8')
        self.time_label.pack(side=tk.LEFT)
        
        # Suggestions
        tk.Label(self.results_frame, text="Security Suggestions:", font=('Segoe UI', 12, 'bold'), bg='#313244', fg='#cdd6f4').pack(anchor=tk.W, padx=20, pady=(15, 5))
        
        self.suggestions_text = tk.Text(self.results_frame, height=6, bg='#1e1e2e', fg='#f38ba8', font=('Segoe UI', 10), bd=0, highlightthickness=1, highlightbackground='#45475a', padx=10, pady=10)
        self.suggestions_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        self.suggestions_text.config(state=tk.DISABLED)

    def toggle_visibility(self):
        if self.show_pwd_var.get():
            self.entry.config(show="")
        else:
            self.entry.config(show="*")

    def on_password_change(self, *args):
        password = self.password_var.get()
        result = self.checker.check_password(password)
        
        # Update colors based on strength
        colors = {
            "Empty": "#cdd6f4",
            "Very Weak (Compromised)": "#f38ba8", # Red
            "Weak": "#fab387", # Orange
            "Moderate": "#f9e2af", # Yellow
            "Strong": "#a6e3a1", # Green
            "Very Strong": "#89b4fa" # Blue
        }
        
        strength = result["strength"]
        color = colors.get(strength, "#cdd6f4")
        
        self.strength_var.set(f"Strength: {strength}")
        self.strength_label.config(fg=color)
        
        self.time_var.set(f"Estimated Time to Crack: {result['time']}")
        
        self.suggestions_text.config(state=tk.NORMAL)
        self.suggestions_text.delete(1.0, tk.END)
        
        if result["suggestions"] and strength != "Empty":
            for s in result["suggestions"]:
                self.suggestions_text.insert(tk.END, f"• {s}\n")
            self.suggestions_text.config(fg="#f38ba8")
        elif strength == "Empty":
             self.suggestions_text.insert(tk.END, "Enter a password to see suggestions.")
             self.suggestions_text.config(fg="#a6adc8")
        else:
            self.suggestions_text.insert(tk.END, "✓ Looking good! Your password is secure.")
            self.suggestions_text.config(fg="#a6e3a1") # Green if good
            
        self.suggestions_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    app = App()
    app.mainloop()
