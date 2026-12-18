from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from src.memory import ConversationMemory
from src.retriever import Retriever
from src.chatbot import Chatbot
from src.app import app


def test_memory_operations():
    mem = ConversationMemory()
    mem.remove_last_message()
    mem.add_message("user", "Halo")
    mem.add_message("assistant", "Hai")
    assert len(mem.get_history()) == 2

    mem.remove_last_message()
    assert mem.get_history() == [{"role": "user", "content": "Halo"}]

    mem.clear()
    assert mem.get_history() == []


def test_format_context():
    assert "Tidak ada konteks" in Retriever.format_context([])

    chunks = [{"source": "buku.pdf", "page": 5, "content": "VLAN membagi broadcast domain."}]
    text = Retriever.format_context(chunks)
    assert "buku.pdf (hal. 5)" in text
    assert "VLAN membagi broadcast domain." in text


def test_chatbot_with_mock_retriever(monkeypatch):
    mock_retriever = MagicMock()
    mock_retriever.retrieve.return_value = [
        {"source": "modul.pdf", "page": 10, "score": 0.2, "content": "DNS menerjemahkan domain."}
    ]
    mock_retriever.format_context.return_value = "[1] Sumber: modul.pdf (hal. 10)\nDNS menerjemahkan domain."

    bot = Chatbot(retriever=mock_retriever)
    mock_resp = MagicMock()
    mock_resp.text = "DNS adalah sistem penamaan domain."
    monkeypatch.setattr(bot, "_generate", lambda model, contents: mock_resp)

    result = bot.send_message([{"role": "user", "content": "Apa itu DNS?"}])

    mock_retriever.retrieve.assert_called_once_with("Apa itu DNS?")
    assert result.reply == "DNS adalah sistem penamaan domain."
    assert len(result.sources) == 1


def test_api_empty_chat_and_reset():
    client = TestClient(app)

    res_chat = client.post("/api/chat", json={"message": "   "})
    assert res_chat.status_code == 200
    assert res_chat.json()["reply"] == "Pesan tidak boleh kosong."

    res_reset = client.post("/api/reset")
    assert res_reset.status_code == 200
    assert res_reset.json()["status"] == "ok"