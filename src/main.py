from src.chatbot import Chatbot
from src.memory import ConversationMemory
from src.config import validate_config
from src.retriever import Retriever


def main():
    validate_config()
    retriever = Retriever()
    bot = Chatbot(retriever=retriever)
    memory = ConversationMemory()
    print("Chatbot AI sederhana yang siap membantu pekerjaan anda.")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "/exit":
            print("Sampai jumpa!")
            break
        if user_input.lower() == "/reset":
            memory.clear()
            print("Bot: Riwayat percakapan telah di-reset.\n")
            continue

        memory.add_message("user", user_input)

        try:
            result = bot.send_message(memory.get_history())
        except Exception as e:
            memory.remove_last_message()
            print(f"Bot: Error: {e}\n")
            continue

        memory.add_message("assistant", result.reply)
        print(f"Bot: {result.reply}\n")

        if result.sources:
            print("Sumber yang diambil:")
            for i, source in enumerate(result.sources, start=1):
                preview = source["content"][:100].replace("\n", " ")
                print(
                    f"  [{i}] {source['source']} "
                    f"(distance={source['score']:.4f}) - {preview}..."
                )
            print()

    
if __name__ == "__main__":
    main()