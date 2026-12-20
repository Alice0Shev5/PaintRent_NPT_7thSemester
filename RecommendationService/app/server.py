import logging
from concurrent import futures

import grpc

from app.generated import recommendation_pb2_grpc
from app.service import RecommendationServicer         # ← ваш класс
from app.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("recommendation-server")


def serve() -> None:
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    recommendation_pb2_grpc.add_RecommendationServiceServicer_to_server(
        RecommendationServicer(), server,
    )
    server.add_insecure_port(f"[::]:{settings.GRPC_PORT}")
    server.start()
    logger.info("RecommendationService listening on :%s", settings.GRPC_PORT)
    server.wait_for_termination()


if __name__ == "__main__":
    serve()