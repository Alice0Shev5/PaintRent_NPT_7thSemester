from decimal import Decimal
from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.model import Painting, PaintingStatus
from app.db.crud.base import BaseCRUD


async def painting_list(
    db: AsyncSession,
    *,
    only_available: bool = False,
    order_by: str = "created_at_desc",
    ) -> list[Painting]:

    stmt = select(Painting)

    if only_available:
        stmt = stmt.where(Painting.status == PaintingStatus.AVAILABLE)

    stmt = stmt.order_by(
        Painting.title if order_by == "title" else Painting.created_at.desc()
    )

    result = await db.execute(stmt)
    return list(result.scalars().all())


class PaintingCRUD(BaseCRUD[Painting]):
    def __init__(self):
        super().__init__(Painting)

    async def create(
        self,
        db: AsyncSession,
        partner_id: UUID,
        title: str,
        author: str,
        price,
        rent_price,
        creation_year: int | None = None,
        status: PaintingStatus = PaintingStatus.AVAILABLE,
    ) -> Painting:
        painting = Painting(
            partner_id=partner_id,
            title=title,
            author=author,
            creation_year=creation_year,
            price=price,
            rent_price=rent_price,
            status=status,
        )
        db.add(painting)

        await db.flush()
        await db.refresh(painting)

        return painting

    async def update_paintings(self, db, painting_id, **kwargs):
        painting = await self.get_by_id(db, painting_id)

        if painting is None:
            return None

        for k, v in kwargs.items():
            setattr(painting, k, v)

        await db.flush()
        return painting


    async def get_by_partner(
        self,
        db: AsyncSession,
        partner_id: UUID,
    ) -> list[Painting]:
        stmt = (
            select(Painting)
            .where(Painting.partner_id == partner_id)
            .order_by(Painting.created_at.desc())
        )
        result = await db.execute(stmt)

        return list(result.scalars().all())

    async def update_status(self, db, painting_id, status) -> Painting | None:
        return await self.update_paintings(db, painting_id, status=status)


    async def get_purchased_ids_by_client(
        self,
        db: AsyncSession,
        client_id: UUID,
    ) -> list[UUID]:
        """ID картин, которые клиент уже купил/арендовал (только оплаченные/подтверждённые заказы)."""
        from app.db.model import Order, OrderItem, OrderStatus

        stmt = (
            select(OrderItem.painting_id)
            .join(Order, Order.id == OrderItem.order_id)
            .where(
                Order.customer_id == client_id,
                Order.status.in_([OrderStatus.PAID, OrderStatus.CONFIRMED]),
            )
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())


    async def get_candidate_ids(
        self,
        db: AsyncSession,
        limit: int = 50,
    ) -> list[UUID]:
        """ID доступных картин — пул кандидатов для рекомендаций."""
        stmt = (
            select(Painting.id)
            .where(Painting.status == PaintingStatus.AVAILABLE)
            .limit(limit)
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_ids(
        self,
        db: AsyncSession,
        ids: list[UUID],
    ) -> list[Painting]:
        """Картины по списку ID (с сохранением порядка из `ids`, если нужно)."""
        if not ids:
            return []
        stmt = select(Painting).where(Painting.id.in_(ids))
        result = await db.execute(stmt)
        paintings = list(result.scalars().all())
        # при желании — отсортировать в порядке `ids`
        by_id = {p.id: p for p in paintings}
        return [by_id[i] for i in ids if i in by_id]

    async def get_purchased_ids_and_authors(
            self,
            db: AsyncSession,
            client_id: UUID,
    ) -> tuple[list[UUID], list[str]]:
        """
        ID купленных картин + авторы этих картин.
        Возвращает: (purchased_ids, purchased_authors)
        """
        from app.db.model import Order, OrderItem, OrderStatus, Painting

        stmt = (
            select(OrderItem.painting_id, Painting.author)
            .join(Order, Order.id == OrderItem.order_id)
            .join(Painting, Painting.id == OrderItem.painting_id)
            .where(
                Order.customer_id == client_id,
                Order.status.in_([OrderStatus.PAID, OrderStatus.CONFIRMED]),
            )
        )
        result = await db.execute(stmt)
        rows = result.all()
        purchased_ids = [r.painting_id for r in rows]
        purchased_authors = list({r.author for r in rows})  # уникальные авторы
        return purchased_ids, purchased_authors


    async def get_candidates_with_authors(
            self,
            db: AsyncSession,
            limit: int = 50,
    ) -> list[tuple[UUID, str]]:
        """ID доступных картин + их авторы."""
        stmt = (
            select(Painting.id, Painting.author)
            .where(Painting.status == PaintingStatus.AVAILABLE)
            .limit(limit)
        )
        result = await db.execute(stmt)
        return [(r.id, r.author) for r in result.all()]