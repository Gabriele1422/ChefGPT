import json

from tests.fakes import PICTURE, answer, call

PHOTO = "data:image/jpeg;base64,ZnJpZGdl"
COOK_FRITTERS = call(
    "cook_recipe", name="fritters", ingredients=[{"name": "eggs", "quantity": 2}]
)


def send(client, message="Hello", path="/chat/stream", **extra):
    body = {"conversation_id": "c1", "message": message, "model": "fake-model"}
    return client.post(path, json=body | extra)


def stream(client, message="Hello", **extra) -> list[dict]:
    return [
        json.loads(line) for line in send(client, message, **extra).iter_lines() if line
    ]


def test_text_is_streamed_in_pieces_and_followed_by_usage(client, llm):
    llm.answers = [answer("Try an omelette")]
    assert stream(client) == [
        {"type": "text", "data": "Try "},
        {"type": "text", "data": "an "},
        {"type": "text", "data": "omelette"},
        {"type": "usage", "data": {"input": 10, "output": 5}},
    ]


def test_cooking_shows_the_picture_and_deducts_the_ingredients(client, llm, inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    llm.answers = [answer(tool_calls=[COOK_FRITTERS]), answer("Enjoy!")]

    assert stream(client, "Yes") == [
        {"type": "tool", "data": "cook_recipe"},
        {"type": "image", "data": PICTURE},
        {"type": "text", "data": "Enjoy!"},
        {"type": "usage", "data": {"input": 20, "output": 10}},
    ]
    assert client.get("/inventory").json()[0]["quantity"] == 4


def test_the_picture_never_reaches_the_model(client, llm, inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    llm.answers = [answer(tool_calls=[COOK_FRITTERS]), answer("Enjoy!")]
    stream(client, "Yes")
    assert llm.received[-1][-1].content == "Recipe cooked"


def test_nothing_is_deducted_when_the_picture_fails(client, llm, inventory, images):
    images.fails = True
    inventory.add_ingredient("eggs", 6, "pcs")
    llm.answers = [answer(tool_calls=[COOK_FRITTERS]), answer("Sorry")]

    events = stream(client, "Yes")

    assert "image" not in [event["type"] for event in events]
    assert llm.received[-1][-1].content == "Error: image model unavailable"
    assert client.get("/inventory").json()[0]["quantity"] == 6


def test_inventory_errors_reach_the_model_as_text(client, llm, inventory):
    inventory.add_ingredient("eggs", 1, "pcs")
    llm.answers = [answer(tool_calls=[COOK_FRITTERS]), answer("Sorry")]
    stream(client, "Yes")
    assert llm.received[-1][-1].content == "Error: there are only 1 pcs of eggs"


def test_web_results_include_the_link(client, llm):
    search = call("search_web", query="rice recipe")
    llm.answers = [answer(tool_calls=[search]), answer("Found one")]
    stream(client)
    assert "https://example.com/fritters" in llm.received[-1][-1].content


def test_old_photos_are_hidden_from_the_model_but_kept_in_history(client, llm):
    llm.answers = [answer("I see eggs"), answer("Added")]

    stream(client, "My fridge", photo=PHOTO)
    assert PHOTO in str(llm.received[0])

    stream(client, "Yes")
    assert PHOTO not in str(llm.received[1])
    assert "[photo already analysed]" in str(llm.received[1])
    assert "I see eggs" in str(llm.received[1])

    history = client.get("/history/c1").json()
    assert history[0]["events"][0] == {"type": "image", "data": PHOTO}
    assert [message["role"] for message in history] == ["user", "assistant"] * 2


def test_conversations_are_separate(client, llm):
    llm.answers = [answer("One"), answer("Two")]
    stream(client, "First")
    stream(client, "Second", conversation_id="c2")

    assert "First" not in str(llm.received[1])
    assert client.get("/history").json() == [
        {"id": "c1", "title": "First"},
        {"id": "c2", "title": "Second"},
    ]


def test_chat_without_streaming_returns_the_whole_answer(client, llm):
    llm.answers = [answer("Hi")]
    assert send(client, path="/chat").json() == {
        "role": "assistant",
        "events": [
            {"type": "text", "data": "Hi"},
            {"type": "usage", "data": {"input": 10, "output": 5}},
        ],
    }


def test_a_failed_answer_sends_an_error_and_leaves_the_history_clean(client):
    assert stream(client)[-1]["type"] == "error"
    assert client.get("/history").json() == []


def test_unknown_models_and_remote_photos_are_rejected(client):
    assert send(client, model="other").status_code == 400
    assert send(client, photo="https://example.com/a.png").status_code == 422
