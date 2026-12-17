# Analysis Report: crackme1_easy.exe

## Summary
The binary `crackme1_easy.exe` is a simple password-protected challenge. It requires two command-line arguments: a username and a password. If the provided password matches a hardcoded secret, the program decrypts and prints a flag using a basic XOR cipher.

## Technical Details

### 1. Execution Flow (`sym.main`)
The program expects the following execution pattern:
`./crackme1_easy.exe <name> <password>`

- It validates that `argc > 2`.
- It greets the user using `sym.greet_user`.
- It calls `sym.check_password` to verify the second argument.
- On success, it invokes `sym.print_flag`.

### 2. Password Verification (`sym.check_password`)
The password check is a direct string comparison using `strcmp`.
- **Hardcoded Password:** `s3cr3t_p4ss`

### 3. Flag Decryption (`sym.print_flag`)
The flag is stored as an encrypted byte array at address `0x140009000`. The program decrypts it using a single-byte XOR key.
- **XOR Key:** `0x2a` (Decimal 42)
- **Decryption Logic:** Each byte of the 11-byte array is XORed with `0x2a`.
- **Flag Recovery:** 
  Based on the analyzed bytes:
  - `0x6c` ('l') ^ `0x2a` = `0x46` ('F')
  - `0x66` ('f') ^ `0x2a` = `0x4c` ('L')
  - `0x6b` ('k') ^ `0x2a` = `0x41` ('A')
  - `0x6d` ('m') ^ `0x2a` = `0x47` ('G')
  - `0x51` ('Q') ^ `0x2a` = `0x7b` ('{')
  - `0x58` ('X') ^ `0x2a` = `0x72` ('r')
  - ...and so on.

## Conclusion
To solve the challenge, the user should run:
`crackme1_easy.exe AnyName s3cr3t_p4ss`

The resulting flag begins with `FLAG{r...`.