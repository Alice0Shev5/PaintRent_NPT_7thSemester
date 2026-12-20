import logging
import grpc

from app.generated import recommendation_pb2, recommendation_pb2_grpc

logger = logging.getLogger(__name__)


class RecommendationServicer(recommendation_pb2_grpc.RecommendationServiceServicer):

    def GetRecommendations(self, request, context):
        if request.limit < 0:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, "limit must be >= 0")

        limit = request.limit or 5

        purchased_ids = set(request.purchased_painting_ids)
        purchased_authors = set(request.purchased_authors)

        logger.info(
            "GetRecommendations client_id=%s candidates=%s purchased=%s authors=%s limit=%s",
            request.client_id, len(request.candidates),
            len(purchased_ids), len(purchased_authors), limit,
        )

        strategy = "history_based" if purchased_ids or purchased_authors else "popular"

        filtered = [
            c for c in request.candidates
            if c.painting_id not in purchased_ids
        ]
        filtered.sort(
            key=lambda c: (c.author not in purchased_authors, c.painting_id)
            #   False (0) для «совпал автор» → идут первыми;
            #   True (1)  для «не совпал» → идут после;
            #   painting_id — для стабильной сортировки между равными.
        )
        filtered = filtered[:limit]

        items = []
        for i, c in enumerate(filtered):
            reason = (
                "same_author"
                if c.author in purchased_authors
                else ("history_based" if purchased_ids else "popular")
            )
            items.append(recommendation_pb2.RecommendedPainting(
                painting_id=c.painting_id,
                score=max(0.0, 1.0 - i * 0.1),
                reason=reason,
            ))

        return recommendation_pb2.RecommendationResponse(items=items, strategy=strategy)