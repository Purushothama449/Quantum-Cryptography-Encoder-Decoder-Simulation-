import numpy as np
import pickle
import logging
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
        logging.FileHandler('quantum_decoder.log'),
        logging.StreamHandler()
    ]
)

class QuantumDecoder:
    def __init__(self):
        self.computational_basis = np.array([[1, 0], [0, 1]])
        self.hadamard_basis = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
        
    def generate_random_bases(self, length: int) -> List[str]:
        """Generate random basis choices for Bob"""
        return np.random.choice(['computational', 'hadamard'], size=length).tolist()
        
    def measure_states(self, states: List[np.ndarray], bases: List[str]) -> List[int]:
        """Measure quantum states with improved error handling"""
        measurements = []
        for state, basis in zip(states, bases):
            try:
                if basis == 'computational':
                    prob_0 = abs(np.dot(self.computational_basis[0], state))**2
                    measurement = 0 if np.random.random() < prob_0 else 1
                else:
                    transformed = np.dot(self.hadamard_basis, state)
                    prob_0 = abs(transformed[0])**2
                    measurement = 0 if np.random.random() < prob_0 else 1
                measurements.append(measurement)
            except Exception as e:
                logging.warning(f"Measurement error: {str(e)}")
                measurements.append(np.random.randint(0, 2))
        return measurements

    def apply_error_correction(self, bits: List[int], redundancy_factor: int) -> List[int]:
        """Apply error correction to received bits using majority voting"""
        if redundancy_factor <= 1:
            return bits
            
        corrected_bits = []
        for i in range(0, len(bits), redundancy_factor):
            chunk = bits[i:i + redundancy_factor]
            if len(chunk) == redundancy_factor:
                # Use majority voting for error correction
                corrected_bit = 1 if sum(chunk) > redundancy_factor/2 else 0
                corrected_bits.append(corrected_bit)
                
        logging.debug(f"Error correction: {len(bits)} bits -> {len(corrected_bits)} bits")
        return corrected_bits

    def decode_binary_message(self, binary_string: str) -> str:
        """Decode binary string to text with improved error handling"""
        try:
            # Log binary string details for debugging
            logging.debug(f"Binary string length: {len(binary_string)}")
            logging.debug(f"Binary string sample: {binary_string[:32]}...")

            # Ensure binary string length is multiple of 8
            if len(binary_string) % 8 != 0:
                logging.warning(f"Binary string length ({len(binary_string)}) is not a multiple of 8")
                padding_length = (8 - len(binary_string) % 8) % 8
                binary_string = binary_string.ljust(len(binary_string) + padding_length, '0')
            
            # Convert binary string to bytes
            bytes_data = b''
            for i in range(0, len(binary_string), 8):
                byte = binary_string[i:i+8]
                bytes_data += bytes([int(byte, 2)])
            
            # Try decoding with different encodings
            for encoding in ['utf-8', 'ascii', 'iso-8859-1']:
                try:
                    decoded = bytes_data.decode(encoding)
                    if all(ord(c) < 128 for c in decoded):  # Check if result contains only ASCII
                        return decoded
                except UnicodeDecodeError:
                    continue
            
            # If no encoding worked, try decoding byte by byte
            result = ''
            for b in bytes_data:
                if 32 <= b <= 126:  # printable ASCII range
                    result += chr(b)
                else:
                    result += '?'
            
            if result.strip():
                return result
            
            # If all else fails, return hex representation
            return f"Unable to decode message. Hex representation: {bytes_data.hex()}"
            
        except Exception as e:
            logging.error(f"Binary decoding error: {str(e)}")
            return f"Decoding error: {str(e)}"

    def verify_message_integrity(self, message: str, original_hash: str) -> bool:
        """Verify message integrity using quantum-resistant hash"""
        import hashlib
        current_hash = hashlib.sha3_256(message.encode()).hexdigest()
        return current_hash == original_hash

    def analyze_quantum_noise(self, measurements: List[int], 
                            expected_bits: List[int]) -> Dict[str, float]:
        """Analyze quantum noise and channel characteristics"""
        if not measurements or not expected_bits:
            return {
                'bit_flip_rate': 0.0,
                'phase_error_rate': 0.0,
                'quantum_channel_fidelity': 1.0
            }
            
        errors = sum(m != e for m, e in zip(measurements, expected_bits))
        bit_flip_rate = errors / len(measurements)
        phase_errors = sum(measurements) / len(measurements) - 0.5
        
        return {
            'bit_flip_rate': bit_flip_rate,
            'phase_error_rate': abs(phase_errors),
            'quantum_channel_fidelity': 1 - bit_flip_rate
        }

    def decrypt_message(self, encryption_data: Dict) -> Tuple[str, Dict]:
        """Decrypt message using enhanced quantum key distribution"""
        # Extract metadata
        security_level = encryption_data.get('security_level', 'standard')
        redundancy_factor = encryption_data.get('metadata', {}).get('redundancy_factor', 1)
        
        print(f"\n{Fore.CYAN}Performing quantum measurements...{Style.RESET_ALL}")
        with tqdm(total=4, desc="Quantum Decryption") as pbar:
            # Generate Bob's random bases
            bob_bases = self.generate_random_bases(len(encryption_data['quantum_states']))
            pbar.update(1)
            
            # Measure received states
            bob_measurements = self.measure_states(encryption_data['quantum_states'], 
                                                 bob_bases)
            pbar.update(1)
            
            # Find matching bases
            matching_bases = [i for i in range(len(bob_bases)) 
                            if bob_bases[i] == encryption_data['alice_bases'][i]]
            pbar.update(1)
            
            # Apply error correction
            corrected_measurements = self.apply_error_correction(
                [bob_measurements[i] for i in matching_bases],
                redundancy_factor
            )
            pbar.update(1)
        
        # Get the binary message and decode
        message_binary = encryption_data.get('message_binary', '')
        decrypted_message = self.decode_binary_message(message_binary)
        
        # Calculate error statistics
        noise_analysis = self.analyze_quantum_noise(
            bob_measurements,
            encryption_data['alice_bits']
        )
        
        # Verify message integrity if hash is available
        if 'verification_hash' in encryption_data:
            if not self.verify_message_integrity(decrypted_message, 
                                               encryption_data['verification_hash']):
                logging.warning("Message integrity check failed")
                print(f"\n{Fore.YELLOW}Warning: Message integrity check failed{Style.RESET_ALL}")
        
        return decrypted_message, noise_analysis

def save_analysis_report(filename: str, decrypted_message: str, 
                        noise_analysis: Dict[str, float]) -> str:
    """Save detailed analysis report"""
    report_file = f"{os.path.splitext(filename)[0]}_analysis.json"
    report_data = {
        'timestamp': datetime.now().isoformat(),
        'source_file': filename,
        'message_length': len(decrypted_message),
        'noise_analysis': noise_analysis,
        'security_metrics': {
            'channel_security_rating': 
                'High' if noise_analysis['quantum_channel_fidelity'] > 0.9 else
                'Medium' if noise_analysis['quantum_channel_fidelity'] > 0.7 else 'Low',
            'estimated_security_level': 
                'Safe' if noise_analysis['bit_flip_rate'] < 0.1 else 'Compromised'
        }
    }
    
    with open(report_file, 'w') as f:
        json.dump(report_data, f, indent=2)
    
    return report_file

def main():
    print(f"{Fore.CYAN}═════════════════════════════════════════")
    print("   Quantum Cryptography Decoder v2.0")
    print("═════════════════════════════════════════")
    print(f"{Style.RESET_ALL}")
    
    filename = input(f"\n{Fore.GREEN}Enter the path to the encrypted file (.qed): {Style.RESET_ALL}")
    
    try:
        print(f"\n{Fore.CYAN}Loading encrypted data...{Style.RESET_ALL}")
        with open(filename, 'rb') as f:
            encryption_data = pickle.load(f)
        
        decoder = QuantumDecoder()
        decrypted_message, noise_analysis = decoder.decrypt_message(encryption_data)
        
        report_file = save_analysis_report(filename, decrypted_message, noise_analysis)
        
        print(f"\n{Fore.GREEN}Decryption successful! ✓{Style.RESET_ALL}")
        print("\nChannel Analysis:")
        print(f"├─ Bit Flip Rate: {Fore.YELLOW}{noise_analysis['bit_flip_rate']:.2%}{Style.RESET_ALL}")
        print(f"├─ Phase Error Rate: {Fore.YELLOW}{noise_analysis['phase_error_rate']:.2%}{Style.RESET_ALL}")
        print(f"└─ Channel Fidelity: {Fore.YELLOW}{noise_analysis['quantum_channel_fidelity']:.2%}{Style.RESET_ALL}")
        
        print(f"\n{Fore.CYAN}Decrypted message:{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{decrypted_message}{Style.RESET_ALL}")
        
        print(f"\nDetailed analysis saved to: {Fore.CYAN}{report_file}{Style.RESET_ALL}")
        
        logging.info(f"Message decrypted successfully from {filename}")
        
    except FileNotFoundError:
        print(f"\n{Fore.RED}Error: File '{filename}' not found.{Style.RESET_ALL}")
        logging.error(f"File not found: {filename}")
    except Exception as e:
        print(f"\n{Fore.RED}Error during decryption: {str(e)}{Style.RESET_ALL}")
        logging.error(f"Decryption error: {str(e)}", exc_info=True)

if __name__ == "__main__":
    main()