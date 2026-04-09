# 🔐 Quantum Cryptography Encoder & Decoder (Simulation)

## 📌 Overview

This project is a **Quantum Cryptography Simulation System** inspired by the **BB84 Quantum Key Distribution protocol**.
It demonstrates secure communication using quantum principles implemented on a classical computer.

---

## 🚀 Features

* 🔑 Quantum-inspired key generation
* ⚛️ Computational & Hadamard basis encoding
* 🔁 Error correction (redundancy-based)
* 📊 Noise analysis (bit flip rate, fidelity)
* 🔐 SHA3-256 integrity verification
* 📁 File-based encryption (.qed format)
* 📷 QR code generation for file sharing
* 📈 Detailed decryption analysis report

---

## 🧠 Concept Used

* Quantum Key Distribution (BB84 - simulated)
* Superposition & measurement
* Error correction techniques
* Cryptographic hashing

---

## 🛠️ Technologies Used

* Python
* NumPy
* Colorama
* tqdm (progress bar)
* qrcode

---

## ⚙️ Installation

```bash
pip install -r requirements.txt
```

---

## ▶️ How to Run

### 🔐 Encryption

```bash
python Enhance.py
```

Enter:

* Secret message
* Security level (1–3)

👉 Output:

* `.qed` encrypted file
* `.json` metadata
* QR code image

---

### 🔓 Decryption

```bash
python Dehance.py
```

Enter:

* Path to `.qed` file

👉 Output:

* Decrypted message
* Noise analysis
* JSON report

---

## 📊 Example Output

### Encryption:

```
Encryption successful!
Encrypted data: quantum_encrypted_xxx.qed
```

### Decryption:

```
Decrypted message: hello

Bit Flip Rate: 27.50%
Channel Fidelity: 72.50%
```

---

## ⚠️ Note

This project is a **simulation** of quantum cryptography and does not use real quantum hardware.

---

## 🎯 Applications

* Secure communication systems
* Educational demonstration of quantum cryptography
* Research prototype

---

## 👨‍💻 Author

Purushothama KC

---

## ⭐ Future Improvements

* GUI application
* Real-time communication
* Attack simulation (eavesdropping detection)
* Graph visualization

---
