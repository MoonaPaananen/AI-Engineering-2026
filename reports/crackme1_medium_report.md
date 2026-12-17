# Analysis Report: crackme1_medium.exe

## Binary Information
- **Binary Type:** PE64 (x86-64)

## Program Flow
The application requires two command-line arguments: a name and a password. Upon execution, it greets the user and invokes the `sym.check_password` function to validate the provided password. If the validation is successful, the program calls `sym.print_flag` to display the flag.

## Findings

### Password Discovery
The password validation is performed within the `sym.check_password` function, which utilizes `strcmp` to compare the user's input against a hardcoded string.
- **Password:** `s3cr3t_p4ss`

### Flag Recovery
The `sym.print_flag` function recovers the flag by iterating through an encoded byte array located at address `0x140009000`. Each byte in the array is decrypted using a bitwise XOR operation with a specific key.
- **XOR Key:** `0x2a` (Decimal: 42)

#### Flag Calculation Example:
- `'l' (0x6c) ^ 0x2a = 'F'`
- `'f' (0x66) ^ 0x2a = 'L'`
- `'k' (0x6b) ^ 0x2a = 'A'`
- `'m' (0x6d) ^ 0x2a = 'G'`
- `'Q' (0x51) ^ 0x2a = '{'`
- `'X' (0x58) ^ 0x2a = 'r'`

## Final Results
- **Password:** `s3cr3t_p4ss`
- **Flag Algorithm:** XOR with `0x2a`
- **Flag:** `FLAG{r...}` (Derived by applying XOR 0x2a to the bytes at `0x140009000`)
