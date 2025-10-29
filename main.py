import json
from datetime import datetime
import sys

class InsufficientBalanceError(Exception):
    """Custom exception for insufficient balance."""
    pass

class InvalidAmountError(Exception):
    """Custom exception for invalid amounts."""
    pass

class BankAccount:
    def __init__(self, account_number, balance=0, transaction_file="transactions.txt"):
        self.account_number = account_number
        self.balance = balance
        self.transaction_file = transaction_file
        self._initialize_transaction_log()
    
    def _initialize_transaction_log(self):
        """Initialize transaction log with header if it doesn't exist."""
        try:
            with open(self.transaction_file, 'a', encoding='utf-8') as file:
                file.write(f"\n{'='*50}\n")
                file.write(f"Transaction Log for Account: {self.account_number}\n")
                file.write(f"Initialized on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                file.write(f"{'='*50}\n")
        except IOError as e:
            print(f"Warning: Could not initialize transaction log: {e}")
        except UnicodeEncodeError:
            # Fallback without special characters
            with open(self.transaction_file, 'a', encoding='utf-8') as file:
                file.write(f"\n{'='*50}\n")
                file.write(f"Transaction Log for Account: {self.account_number}\n")
                file.write(f"Initialized on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                file.write(f"{'='*50}\n")
    
    def _log_transaction(self, transaction_type, amount, status="Success"):
        """Log transaction details to file using 'with' statement."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Use INR instead of ₹ symbol for compatibility
        log_entry = f"{timestamp} | {transaction_type:10} | INR{amount:8.2f} | Balance: INR{self.balance:8.2f} | {status}\n"
        
        try:
            with open(self.transaction_file, 'a', encoding='utf-8') as file:
                file.write(log_entry)
        except IOError as e:
            print(f"Warning: Could not write to transaction log: {e}")
        except UnicodeEncodeError:
            # Retry without any special characters
            try:
                with open(self.transaction_file, 'a') as file:
                    file.write(f"{timestamp} | {transaction_type:10} | INR{amount:8.2f} | Balance: INR{self.balance:8.2f} | {status}\n")
            except Exception as e:
                print(f"Failed to write transaction log: {e}")
    
    def _validate_amount(self, amount):
        """Validate if amount is positive and numeric."""
        if not isinstance(amount, (int, float)):
            raise ValueError("Amount must be a number.")
        if amount <= 0:
            raise InvalidAmountError("Amount must be positive.")
        return True
    
    def deposit(self, amount):
        try:
            self._validate_amount(amount)
            self.balance += amount
            print(f"✅ INR {amount:.2f} deposited successfully. Current balance: INR {self.balance:.2f}")
            self._log_transaction("DEPOSIT", amount, "Success")
            
        except (ValueError, InvalidAmountError) as e:
            error_msg = f"Deposit failed: {e}"
            print(f"❌ {error_msg}")
            self._log_transaction("DEPOSIT", amount, f"Failed: {e}")
            raise
    
    def withdraw(self, amount):
        try:
            self._validate_amount(amount)
            
            if amount > self.balance:
                raise InsufficientBalanceError(
                    f"Insufficient balance. Available: INR {self.balance:.2f}, Required: INR {amount:.2f}"
                )
            
            self.balance -= amount
            print(f"✅ INR {amount:.2f} withdrawn successfully. Remaining balance: INR {self.balance:.2f}")
            self._log_transaction("WITHDRAW", amount, "Success")
            
        except (ValueError, InvalidAmountError, InsufficientBalanceError) as e:
            error_msg = f"Withdrawal failed: {e}"
            print(f"❌ {error_msg}")
            self._log_transaction("WITHDRAW", amount, f"Failed: {e}")
            raise
    
    def check_balance(self):
        print(f"💰 Current balance: INR {self.balance:.2f}")
        self._log_transaction("BALANCE_CHECK", 0, "Success")
        return self.balance
    
    def view_transaction_history(self):
        """Display transaction history from file."""
        try:
            with open(self.transaction_file, 'r', encoding='utf-8') as file:
                print(f"\n{'='*60}")
                print(f"TRANSACTION HISTORY - Account: {self.account_number}")
                print(f"{'='*60}")
                content = file.read()
                if content.strip():
                    print(content)
                else:
                    print("No transactions found.")
        except FileNotFoundError:
            print("❌ Transaction history not available.")
        except IOError as e:
            print(f"❌ Error reading transaction history: {e}")
        except UnicodeDecodeError:
            # Fallback for encoding issues
            try:
                with open(self.transaction_file, 'r') as file:
                    print(f"\n{'='*60}")
                    print(f"TRANSACTION HISTORY - Account: {self.account_number}")
                    print(f"{'='*60}")
                    content = file.read()
                    if content.strip():
                        print(content)
                    else:
                        print("No transactions found.")
            except Exception as e:
                print(f"❌ Error reading transaction history: {e}")

class ATM:
    def __init__(self):
        self.accounts = {}
        self._load_accounts()
    
    def _load_accounts(self):
        """Load sample accounts for demonstration."""
        # In a real system, this would load from a database
        self.accounts = {
            "123456": BankAccount("123456", 5000),
            "654321": BankAccount("654321", 10000),
            "111111": BankAccount("111111", 2500)
        }
    
    def get_account(self, account_number):
        """Retrieve account by number."""
        return self.accounts.get(account_number)
    
    def authenticate_user(self):
        """Simple authentication mechanism."""
        try:
            account_number = input("Enter your account number: ").strip()
            account = self.get_account(account_number)
            
            if account:
                print(f"✅ Welcome! Account {account_number} authenticated.")
                return account
            else:
                print("❌ Account not found. Please try again.")
                return None
                
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return None
    
    def display_menu(self):
        print("\n" + "="*50)
        print("WELCOME TO PYTHON ATM SYSTEM")
        print("="*50)
        print("1. Check Balance")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. View Transaction History")
        print("5. Exit")
        print("="*50)

def safe_input(prompt):
    """Safely handle input with encoding issues."""
    try:
        return input(prompt)
    except UnicodeDecodeError:
        print("Encoding error. Please try again.")
        return ""
    except Exception as e:
        print(f"Input error: {e}")
        return ""

def main():
    atm = ATM()
    
    # Authenticate user
    account = atm.authenticate_user()
    if not account:
        print("❌ Authentication failed. Exiting...")
        return
    
    print(f"🎉 Login successful! Welcome to your account.")
    
    while True:
        atm.display_menu()
        
        try:
            choice = safe_input("Enter your choice (1-5): ").strip()
            
            if choice == '1':
                account.check_balance()
                
            elif choice == '2':
                try:
                    amount_input = safe_input("Enter deposit amount: INR ")
                    amount = float(amount_input)
                    account.deposit(amount)
                except ValueError:
                    print("❌ Invalid input! Please enter a valid number.")
                except InvalidAmountError:
                    print("❌ Please enter a positive amount.")
                
            elif choice == '3':
                try:
                    amount_input = safe_input("Enter withdrawal amount: INR ")
                    amount = float(amount_input)
                    account.withdraw(amount)
                except ValueError:
                    print("❌ Invalid input! Please enter a valid number.")
                except (InvalidAmountError, InsufficientBalanceError) as e:
                    print(f"❌ {e}")
                
            elif choice == '4':
                account.view_transaction_history()
                
            elif choice == '5':
                print("Thank you for using our ATM! Have a great day!")
                break
                
            else:
                print("❌ Invalid choice! Please enter a number between 1-5.")
                
        except KeyboardInterrupt:
            print("\n\n⚠️  Session interrupted. Thank you for using our ATM!")
            break
        except Exception as e:
            print(f"❌ An unexpected error occurred: {e}")

# Additional utility function to demonstrate file handling
def generate_transaction_report(account_number):
    """Generate a formatted transaction report."""
    filename = f"transactions_{account_number}.txt"
    
    try:
        with open("transactions.txt", 'r', encoding='utf-8') as source_file:
            transactions = source_file.readlines()
        
        # Filter transactions for the specific account
        account_transactions = [t for t in transactions if account_number in t]
        
        with open(filename, 'w', encoding='utf-8') as report_file:
            report_file.write(f"TRANSACTION REPORT\n")
            report_file.write(f"Account: {account_number}\n")
            report_file.write(f"Generated on: {datetime.now()}\n")
            report_file.write("="*60 + "\n")
            for transaction in account_transactions:
                report_file.write(transaction)
        
        print(f"Transaction report generated: {filename}")
        
    except FileNotFoundError:
        print("❌ Transaction file not found.")
    except IOError as e:
        print(f"❌ Error generating report: {e}")
    except UnicodeDecodeError:
        print("❌ Encoding error in transaction file.")

if __name__ == "__main__":
    # Set default encoding to UTF-8 for better compatibility
    if sys.platform.startswith('win'):
        import os
        os.system('chcp 65001 > nul')  # Set UTF-8 code page on Windows
    
    print("Initializing ATM System...")
    main()