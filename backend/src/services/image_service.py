from openai import AsyncOpenAI


class ImageService:
    def __init__(self, client: AsyncOpenAI, model: str):
        self.client = client
        self.model = model

    async def draw_dish(self, name: str) -> str:
        response = await self.client.images.generate(
            model=self.model,
            prompt=f"Appetising photo of a freshly cooked dish on a plate: {name}",
            size="1024x1024",
        )
        return f"data:image/png;base64,{response.data[0].b64_json}"
