class Wallet:
    def __init__(self, name, saldo=0, premium=False, umur_akun=0, transaksi_harian=0):
        """Initialize a new wallet.

        Args:
            name (str): Owner's name.
            saldo (float): Initial balance (default 0).
            premium (bool): Premium account flag (default False).
            umur_akun (int): Age of account in days (default 0).
            transaksi_harian (int): Daily transaction count (default 0).
        """
        self.name = name
        self.saldo = saldo
        self.premium = premium
        self.umur_akun = umur_akun
        self.transaksi_harian = transaksi_harian

    def topup(self, amount):
        """Add funds to the wallet with fees and bonuses.

        Returns True if successful, False otherwise.
        """
        if amount <= 0:
            return False

        # calculate fee
        if amount < 100_000:
            fee = amount * 0.02
        elif amount <= 500_000:
            fee = amount * 0.015
        else:
            fee = amount * 0.01

        bonus = 0
        if amount > 1_000_000:
            bonus = 10_000

        total = amount - fee + bonus

        # ensure balance cap of 10 million
        if self.saldo + total > 10_000_000:
            return False

        self.saldo += total
        return True

    def transfer(self, target, amount):
        """Transfer funds to another wallet.

        Returns True if successful, False otherwise.
        """
        if amount <= 0:
            return False

        limit = 2_000_000
        if self.premium:
            limit = 10_000_000

        if amount > limit:
            return False

        if self.saldo - amount < 10_000:
            # maintain minimum balance of 10k
            return False

        if self.detect_fraud(amount):
            return False

        self.saldo -= amount
        target.saldo += amount
        self.transaksi_harian += 1
        return True

    def tarik(self, amount):
        """Withdraw funds from the wallet.

        Returns True if successful, False otherwise.
        """
        if amount <= 0:
            return False

        if amount > self.saldo:
            return False

        self.saldo -= amount
        return True

    def detect_fraud(self, amount):
        """Simple fraud detection rules."""
        if (
            amount > 5_000_000
            and self.umur_akun < 7
            and self.transaksi_harian > 3
        ):
            return True
        return False

    def status(self):
        """Return status string based on balance."""
        if self.saldo == 0:
            return "KOSONG"
        elif self.saldo < 100_000:
            return "MINIMUM"
        elif self.saldo < 1_000_000:
            return "NORMAL"
        else:
            return "SULTAN"


# Example usage (for demonstration purposes only)
if __name__ == "__main__":
    alice = Wallet("Alice", saldo=50_000)
    bob = Wallet("Bob", saldo=500_000, premium=True, umur_akun=10)

    print(f"Alice status: {alice.status()}, balance {alice.saldo}")
    print(f"Bob status: {bob.status()}, balance {bob.saldo}")

    print("Top-up Alice with 200000")
    alice.topup(200_000)
    print(f"Alice balance: {alice.saldo}")

    print("Transfer from Bob to Alice: 100000")
    bob.transfer(alice, 100_000)
    print(f"Alice balance: {alice.saldo}, Bob balance: {bob.saldo}")

