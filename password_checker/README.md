# 🛡️ ML-Powered Password Strength Checker

A sophisticated and modern GUI application that evaluates password strength in real-time. Moving beyond simple regex checks (which are easily fooled), this checker uses a powerful hybrid approach combining a **Machine Learning Random Forest Classifier** with the **zxcvbn probabilistic engine** to accurately determine a password's true resistance to cracking.

## ✨ Features

* **Hybrid ML Engine:** Uses a custom Scikit-Learn `RandomForestClassifier` trained on extracted features (entropy, variety, lengths) and ensembles it with `zxcvbn`'s pattern recognition (dictionary words, l33t speak, keyboard sequences).
* **Real-time Analysis:** Get instant feedback on your password strength as you type.
* **Smart Suggestions:** Receive actionable, contextual advice on how to improve your specific password based on ML heuristics.
* **Time-to-Crack Estimation:** Calculates a realistic estimation of how long the password would take to crack by a modern brute-force attack.
* **Compromised Password Check:** Instantly flags passwords that appear in common breached password lists.
* **Auto-Training:** If the ML model is missing, the application automatically generates a synthetic dataset and trains a new model on the fly.
* **Modern UI:** A clean, dark-mode inspired dashboard built with Tkinter.

## 📦 Prerequisites

* Python 3.x

## 🚀 Installation

1. Clone or navigate to the project directory.
2. Install the required machine learning dependencies:
   ```bash
   pip install scikit-learn joblib zxcvbn
   ```

## 🎮 Usage

Run the main application from your terminal:

```bash
python main.py
```

*Note: The first time you run the application, it may take a few seconds to boot as it generates the synthetic dataset and trains the initial `ml_model.joblib` file if it doesn't already exist.*

## 📂 Project Structure

* `main.py`: The main Tkinter UI application and evaluation logic.
* `train_ml_model.py`: A dedicated script that handles feature extraction, dataset generation, and model training.
* `ml_model.joblib`: The serialized Scikit-Learn Random Forest model (generated automatically).
* `common_passwords.txt`: A text file containing a list of universally bad and commonly breached passwords.

## 🧠 How the ML Works

Instead of just checking if a password has an uppercase letter and a number, the application extracts a feature vector (e.g., character pool size, entropy calculations, variety ratios). It then passes this vector to the trained Random Forest model. Concurrently, it passes the raw password to the `zxcvbn` engine which checks for predictable sequences and patterns. The scores from both engines are combined to form a final resilient score between 0 (Weak) and 4 (Very Strong).
