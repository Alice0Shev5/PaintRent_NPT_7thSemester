import asyncio
import grpc
from app.generated import recommendation_pb2, recommendation_pb2_grpc


async def main():
    async with grpc.aio.insecure_channel("localhost:50051") as channel:
        stub = recommendation_pb2_grpc.RecommendationServiceStub(channel)
        req = recommendation_pb2.RecommendationRequest(
            client_id="test",
            candidate_painting_ids=["a", "b", "c"],
            limit=2,
        )
        resp = await stub.GetRecommendations(req, timeout=2.0)
        print("OK. strategy =", resp.strategy)
        for item in resp.items:
            print(f"  {item.painting_id}  score={item.score}  reason={item.reason}")


if __name__ == "__main__":
    asyncio.run(main())