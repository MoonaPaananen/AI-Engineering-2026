// crackme1.c - small test target for the binary analysis agents
#include <stdio.h>
#include <string.h>

// Secret flag, XOR-encoded with key 0x2A so it does not show up in `strings`
static const unsigned char encoded_flag[] = {
    0x6c, 0x66, 0x6b, 0x6d, 0x51, 0x58, 0x1f, 0x49, 0x1e, 0x59, 0x5e, 0x57
};

static void print_flag(void) {
    char flag[sizeof(encoded_flag) + 1];
    for (size_t i = 0; i < sizeof(encoded_flag); i++) {
        flag[i] = encoded_flag[i] ^ 0x2A;
    }
    flag[sizeof(encoded_flag)] = '\0';
    printf("Flag: %s\n", flag);
}

static int check_password(const char *input) {
    // Hardcoded password: should be found from strings or decompilation
    return strcmp(input, "s3cr3t_p4ss") == 0;
}

static void greet_user(const char *name) {
    char buffer[16];
    // Vulnerability: no length check -> stack buffer overflow
    strcpy(buffer, name);
    printf("Hello, %s!\n", buffer);
}

int main(int argc, char *argv[]) {
    if (argc < 3) {
        printf("Usage: %s <name> <password>\n", argv[0]);
        return 1;
    }

    greet_user(argv[1]);

    if (check_password(argv[2])) {
        printf("Access granted\n");
        print_flag();
    } else {
        printf("Wrong password\n");
    }
    return 0;
}