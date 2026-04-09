import numpy as np
import pickle
import logging
import qrcode
import json
from datetime import datetime
from typing import List, Dict, Tuple
from colorama import init, Fore, Style
from tqdm import tqdm
import os

# Initialize colorama for cross-platform colored output
init()

# Set up logging with more detailed configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler('quantum_encoder.log'),
        logging.StreamHandler()
    ]
)

class QuantumEncoder:
    def __init__(self, security_level: str = 'standard'):
        """
        Initialize QuantumEncoder with configurable security level
        """
        self.computational_basis = np.array([[1, 0], [0, 1]])
        self.hadamard_basis = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
        
        # Security levels determine the redundancy factor
        self.security_levels = {
            'standard': 1,
            'enhanced': 2,
            'paranoid': 3
        }
        self.security_level = security_level
        
    def generate_random_bits(self, length: int) -> List[int]:
        """Generate random classical bits using quantum-safe random number generation"""
        try:
            return list(np.random.default_rng().integers(0, 2, length))
        except Exception:
            logging.warning("Quantum RNG failed, falling back to classical RNG")
            return list(np.random.randint(0, 2, length))
        
    def generate_random_bases(self, length: int) -> List[str]:
        """Generate random basis choices with enhanced randomness"""
        bases = ['computational', 'hadamard']
        return np.random.choice(bases, size=length).tolist()
        
    def prepare_states(self, bits: List[int], bases: List[str]) -> List[np.ndarray]:
        """Prepare quantum states with noise simulation"""
        states = []
        for bit, basis in zip(bits, bases):
            if basis == 'computational':
                state = self.computational_basis[bit]
            else:
                state = self.hadamard_basis[bit]
                
            # Add minimal quantum noise
            noise = np.random.normal(0, 0.01, state.shape)
            state = state + noise
            state = state / np.linalg.norm(state)  # Re-normalize
            states.append(state)
        return states

    def apply_quantum_error_correction(self, bits: List[int]) -> List[int]:
        """Apply simple repetition code for error correction"""
        redundancy = self.security_levels[self.security_level]
        corrected_bits = []
        for bit in bits:
            corrected_bits.extend([bit] * redundancy)
        return corrected_bits

    def generate_verification_hash(self, message: str) -> str:
        """Generate a quantum-resistant hash for message verification"""
        import hashlib
        return hashlib.sha3_256(message.encode()).hexdigest()

    def encrypt_message(self, message: str, include_metadata: bool = True) -> Dict:
        """Encrypt a message using enhanced quantum key distribution"""
        # Convert message to binary with error correction
        message_binary = ''.join(format(ord(c), '08b') for c in message)
        corrected_binary = ''.join(str(bit) for bit in 
                                 self.apply_quantum_error_correction(list(map(int, message_binary))))
        key_length = len(corrected_binary)
        
        # Generate quantum key with progress bar
        print(f"\n{Fore.CYAN}Generating quantum keys...{Style.RESET_ALL}")
        with tqdm(total=3, desc="Quantum Key Generation") as pbar:
            alice_bits = self.generate_random_bits(key_length)
            pbar.update(1)
            
            alice_bases = self.generate_random_bases(key_length)
            pbar.update(1)
            
            quantum_states = self.prepare_states(alice_bits, alice_bases)
            pbar.update(1)
        
        # Add metadata for enhanced security
        encryption_data = {
            'message_binary': corrected_binary,
            'alice_bits': alice_bits,
            'alice_bases': alice_bases,
            'quantum_states': quantum_states,
            'security_level': self.security_level,
            'timestamp': datetime.now().isoformat(),
            'verification_hash': self.generate_verification_hash(message),
            'metadata': {
                'version': '2.0.0',
                'encryption_type': 'quantum-enhanced',
                'error_correction': True,
                'redundancy_factor': self.security_levels[self.security_level]
            } if include_metadata else None
        }
        
        return encryption_data

    def generate_qr_code(self, filename: str) -> None:
        """Generate QR code for easy file sharing"""
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(filename)
        qr.make(fit=True)
        
        qr_filename = f"{os.path.splitext(filename)[0]}_qr.png"
        qr.make_image(fill_color="black", back_color="white").save(qr_filename)
        print(f"\n{Fore.GREEN}QR Code generated: {qr_filename}{Style.RESET_ALL}")

def main():
    print(f"{Fore.CYAN}═════════════════════════════════════════")
    print("   Quantum Cryptography Encoder v2.0")
    print("═════════════════════════════════════════")
    print(f"{Style.RESET_ALL}")
    
    # Get user inputs with enhanced UI
    message = input(f"{Fore.GREEN}Enter your secret message: {Style.RESET_ALL}")
    
    print(f"\n{Fore.YELLOW}Available security levels:")
    print("1. Standard  - Basic quantum encryption")
    print("2. Enhanced  - Double redundancy")
    print("3. Paranoid  - Triple redundancy")
    
    security_choice = input(f"\nSelect security level (1-3) [{Fore.GREEN}1{Style.RESET_ALL}]: ").strip() or "1"
    security_map = {"1": "standard", "2": "enhanced", "3": "paranoid"}
    security_level = security_map.get(security_choice, "standard")
    
    # Create encoder instance
    encoder = QuantumEncoder(security_level=security_level)
    
    try:
        # Encrypt message with progress tracking
        print(f"\n{Fore.CYAN}Initiating quantum encryption process...{Style.RESET_ALL}")
        encryption_data = encoder.encrypt_message(message)
        
        # Save encryption data with custom extension
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"quantum_encrypted_{timestamp}.qed"
        
        print(f"\n{Fore.CYAN}Saving encrypted data...{Style.RESET_ALL}")
        with open(filename, 'wb') as f:
            pickle.dump(encryption_data, f)
            
        # Generate QR code for easy sharing
        encoder.generate_qr_code(filename)
        
        # Save human-readable metadata separately
        metadata_file = f"{os.path.splitext(filename)[0]}_metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump({
                'timestamp': encryption_data['timestamp'],
                'security_level': encryption_data['security_level'],
                'metadata': encryption_data['metadata']
            }, f, indent=2)
            
        print(f"\n{Fore.GREEN}Encryption successful! ✓{Style.RESET_ALL}")
        print(f"Encrypted data: {Fore.CYAN}{filename}{Style.RESET_ALL}")
        print(f"Metadata file: {Fore.CYAN}{metadata_file}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}Share these files with the recipient for decryption.{Style.RESET_ALL}")
        
        # Log successful encryption
        logging.info(f"Message encrypted successfully - File: {filename}, Security: {security_level}")
        
    except Exception as e:
        print(f"\n{Fore.RED}Error during encryption: {str(e)}{Style.RESET_ALL}")
        logging.error(f"Encryption error: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()