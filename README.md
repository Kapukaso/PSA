# 🛡️ Password Strength Checker

This project is a desktop application that helps users understand how secure their passwords are. Instead of relying only on basic rules like minimum length or requiring numbers, it evaluates several characteristics of a password to provide a more realistic strength assessment.

## Features

* Checks password strength as you type.
* Analyses factors such as length, character variety, and randomness.
* Provides suggestions to create stronger passwords.
* Estimates how difficult the password would be to crack.
* Warns if the password matches commonly used or previously compromised passwords.
* Automatically creates and trains the scoring model if one is not already available.
* Includes a simple dark-themed interface built with Tkinter.

## Requirements

* Python 3.x

Install the required packages:

```bash
pip install scikit-learn joblib zxcvbn
```

## Running the Project

Start the application with:

```bash
python main.py
```

On the first launch, the application may take a little longer to open because it generates training data and creates the machine learning model if it has not been generated before.

## Project Files

* `main.py` – Runs the application and handles password evaluation.
* `train_ml_model.py` – Generates training data and trains the machine learning model.
* `ml_model.joblib` – Saved machine learning model created after training.
* `common_passwords.txt` – List of commonly used passwords for comparison.

## How It Works

The application combines two approaches to evaluate passwords.

First, it extracts useful information from the password, such as its length, the mix of different character types, and an estimate of its randomness. These values are then used by a machine learning model to predict the overall password strength.

At the same time, the password is analysed for predictable patterns such as dictionary words, repeated characters, keyboard sequences, and common substitutions. The results from both methods are combined to produce the final strength rating.

This approach provides a more balanced assessment than relying on simple password rules alone.

## Technologies Used

* Python
* Tkinter
* Scikit-learn
* Random Forest Classifier
* Joblib
* zxcvbn
