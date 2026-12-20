from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class RecommendationRequest(_message.Message):
    __slots__ = ("client_id", "purchased_painting_ids", "candidates", "purchased_authors", "limit")
    CLIENT_ID_FIELD_NUMBER: _ClassVar[int]
    PURCHASED_PAINTING_IDS_FIELD_NUMBER: _ClassVar[int]
    CANDIDATES_FIELD_NUMBER: _ClassVar[int]
    PURCHASED_AUTHORS_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    client_id: str
    purchased_painting_ids: _containers.RepeatedScalarFieldContainer[str]
    candidates: _containers.RepeatedCompositeFieldContainer[CandidatePainting]
    purchased_authors: _containers.RepeatedScalarFieldContainer[str]
    limit: int
    def __init__(self, client_id: _Optional[str] = ..., purchased_painting_ids: _Optional[_Iterable[str]] = ..., candidates: _Optional[_Iterable[_Union[CandidatePainting, _Mapping]]] = ..., purchased_authors: _Optional[_Iterable[str]] = ..., limit: _Optional[int] = ...) -> None: ...

class CandidatePainting(_message.Message):
    __slots__ = ("painting_id", "author")
    PAINTING_ID_FIELD_NUMBER: _ClassVar[int]
    AUTHOR_FIELD_NUMBER: _ClassVar[int]
    painting_id: str
    author: str
    def __init__(self, painting_id: _Optional[str] = ..., author: _Optional[str] = ...) -> None: ...

class RecommendationResponse(_message.Message):
    __slots__ = ("items", "strategy")
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    STRATEGY_FIELD_NUMBER: _ClassVar[int]
    items: _containers.RepeatedCompositeFieldContainer[RecommendedPainting]
    strategy: str
    def __init__(self, items: _Optional[_Iterable[_Union[RecommendedPainting, _Mapping]]] = ..., strategy: _Optional[str] = ...) -> None: ...

class RecommendedPainting(_message.Message):
    __slots__ = ("painting_id", "score", "reason")
    PAINTING_ID_FIELD_NUMBER: _ClassVar[int]
    SCORE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    painting_id: str
    score: float
    reason: str
    def __init__(self, painting_id: _Optional[str] = ..., score: _Optional[float] = ..., reason: _Optional[str] = ...) -> None: ...
