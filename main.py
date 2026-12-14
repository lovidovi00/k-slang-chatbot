"""Chatbot in the terminal (command line).

Run it with:  python main.py
Type a Korean word (킹받네) or its pronunciation in English letters (kingbatne).
Type 'exit' to quit.
"""

from chatbot import chatbot_response

print("=" * 45)
print("       Korean Slang Dictionary Chatbot")
print("=" * 45)

print("Enter a Korean word to search.")
print("Up to 100 results can be requested.")
print("Type 'exit' to quit.")

# Keep asking for words until the user types "exit"
while True:

    user_input = input("\nYou: ").strip()

    if user_input.lower() == "exit":
        print("Chatbot: Goodbye!")
        break

    # Empty input: ask again
    if not user_input:
        continue

    response = chatbot_response(user_input)

    print("\nChatbot:")
    print(response)
