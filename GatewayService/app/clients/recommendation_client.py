import os
import grpc

from app.generated import recommendation_pb2, recommendation_pb2_grpc

GRPC_HOST = os.getenv("RECOMMENDATION_HOST", "localhost")
GRPC_PORT = os.getenv("RECOMMENDATION_PORT", "50051")


class RecommendationClient:
    def __init__(self, host: str = GRPC_HOST, port: str = GRPC_PORT):
        self._channel = grpc.aio.insecure_channel(f"{host}:{port}")
        self._stub = recommendation_pb2_grpc.RecommendationServiceStub(self._channel)

    async def get_recommendations(
            self,
            client_id: str,
            purchased_painting_ids: list[str],
            purchased_authors: list[str],
            candidates: list[tuple[str, str]],
            limit: int = 5,
    ) -> recommendation_pb2.RecommendationResponse:
        req = recommendation_pb2.RecommendationRequest(
            client_id=client_id,
            purchased_painting_ids=purchased_painting_ids,
            purchased_authors=purchased_authors,
            candidates=[
                recommendation_pb2.CandidatePainting(painting_id=pid, author=author)
                for pid, author in candidates
            ],
            limit=limit,
        )
        return await self._stub.GetRecommendations(req, timeout=2.0)
    async def close(self) -> None:
        await self._channel.close()