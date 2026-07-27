import random
import string
import math
import os
from sklearn.ensemble import RandomForestClassifier
import joblib

def calculate_entropy(password):
    pool = 0
    if any(c.islower() for c in password): pool += 26
    if any(c.isupper() for c in password): pool += 26
    if any(c.isdigit() for c in password): pool += 10
    if any(c in string.punctuation for c in password): pool += len(string.punctuation)
    if pool == 0:
        return 0
    return len(password) * math.log2(pool)

def extract_features(password):
    return [
        len(password),
        sum(1 for c in password if c.islower()),
        sum(1 for c in password if c.isupper()),
        sum(1 for c in password if c.isdigit()),
        sum(1 for c in password if c in string.punctuation),
        len(set(password)),
        calculate_entropy(password)
    ]

def generate_dataset(num_samples=5000):
    try:
        from zxcvbn import zxcvbn
    except ImportError:
        print("Please install zxcvbn: pip install zxcvbn")
        return [], []
        
    X = []
    y = []
    
    # Generate random passwords of varying lengths and complexities
    for _ in range(num_samples):
        length = random.randint(3, 20)
        
        # Determine what pools to use to ensure variety in strength
        pools = []
        if random.random() > 0.2: pools.append(string.ascii_lowercase)
        if random.random() > 0.4: pools.append(string.ascii_uppercase)
        if random.random() > 0.3: pools.append(string.digits)
        if random.random() > 0.6: pools.append(string.punctuation)
        
        if not pools:
            pools = [string.ascii_lowercase]
            
        all_chars = "".join(pools)
        password = "".join(random.choice(all_chars) for _ in range(length))
        
        features = extract_features(password)
        score = zxcvbn(password)['score']  # 0 to 4
        
        X.append(features)
        y.append(score)
        
    # Add some common bad passwords
    bad_passwords = ["123456", "password", "123456789", "12345", "12345678", "111111", "1234567", "sunshine", "qwerty", "iloveyou"]
    for bp in bad_passwords:
        X.append(extract_features(bp))
        y.append(zxcvbn(bp)['score'])
        
    return X, y

def train_and_save_model(model_path='ml_model.joblib'):
    print("Generating synthetic dataset for ML model...")
    X, y = generate_dataset(5000)
    
    if not X:
        return False
        
    print(f"Training Random Forest model on {len(X)} samples...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=10)
    clf.fit(X, y)
    
    print(f"Saving model to {model_path}...")
    joblib.dump(clf, model_path)
    print("ML model trained and saved successfully.")
    return True

if __name__ == "__main__":
    train_and_save_model()
