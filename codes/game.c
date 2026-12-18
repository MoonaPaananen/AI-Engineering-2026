//Guessing game
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main() {
    int secret, guess;
    int attempts = 0;

    srand(time(NULL));
    secret = rand() % 100 + 1;

    printf("Welcome to the guessing game!\n");
    printf("Guess a number between 1 and 100.\n");

    do {
        printf("Your guess: ");
        scanf("%d", &guess);

        attempts++;

        if (guess < secret) {
            printf("Too low!\n");
        }
        else if (guess > secret) {
            printf("Too high!\n");
        }
        else {
            printf("Correct! You won!\n");
            printf("Attempts: %d\n", attempts);
        }

    } while (guess != secret);

    return 0;
}
