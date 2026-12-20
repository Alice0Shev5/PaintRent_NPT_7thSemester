from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from uuid import UUID
from typing import List

from app.api.deps import get_db, require_role, get_current_user
from app.db.crud.order import OrderCRUD
from app.db.crud.cart import CartCRUD
from app.db.model import UserRole, Order, OrderStatus, OrderItem, User
from app.schemas.order import OrderCreate, OrderRead

from app.core.rabbit import publish_notification

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
async def create_order(
        data: OrderCreate,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_role(UserRole.CLIENT))
):
    """Создать заказ из корзины."""
    cart_crud = CartCRUD()
    order_crud = OrderCRUD()

    # 1. Получаем корзину пользователя (вместе с картинами)
    cart = await cart_crud.get_or_create_by_user(db, current_user.id)

    if not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # 2. Создаем заказ (вся логика внутри CRUD)
    try:
        order = await order_crud.create_order_from_cart(
            db,
            customer_id=current_user.id,
            cart=cart,
            order_type=data.type
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # 3.1. Клиенту
    partner_paintings = await order_crud.get_partner_paintings_map(db, order.id)

    await publish_notification(
        user_id=str(current_user.id),
        message=(
            f"Ваш заказ №{str(order.id)[:8]} успешно создан. "
            f"Сумма: {order.total_price} ₽. Ожидайте подтверждения от партнёров."
        )
    )

    # 3.2. Партнёрам (по одному уведомлению на партнёра)
    for partner_id, titles in partner_paintings.items():
        await publish_notification(
            user_id=partner_id,
            message=(
                f"На ваши картины ({', '.join(titles)}) оформлен заказ "
                f"№{str(order.id)[:8]}. Пожалуйста, подтвердите их наличие."
            )
        )

    return order


@router.get("/my", response_model=List[OrderRead])
async def get_my_orders(
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_role(UserRole.CLIENT))
):
    """История заказов клиента."""
    crud = OrderCRUD()
    return await crud.get_by_customer(db, current_user.id)


@router.patch("/items/{item_id}/confirm", status_code=status.HTTP_200_OK)
async def confirm_item(
        item_id: UUID,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_role(UserRole.PARTNER))
):
    """Партнёр подтверждает наличие картины."""
    crud = OrderCRUD()
    try:
        item = await crud.confirm_order_item(db, item_id, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not item:
        raise HTTPException(status_code=404, detail="Order item not found")

    order = item.order
    painting_title = item.painting.title if item.painting else "картина"

    # Уведомление клиенту: партнёр подтвердил позицию
    await publish_notification(
        user_id=str(order.customer_id),
        message=(
            f"Партнёр подтвердил наличие картины «{painting_title}» "
            f"в заказе №{str(order.id)[:8]}."
        )
    )

    # Если заказ стал CONFIRMED — отдельное уведомление
    if order.status == OrderStatus.CONFIRMED:
        await publish_notification(
            user_id=str(order.customer_id),
            message=(
                f"Все картины в заказе №{str(order.id)[:8]} подтверждены. "
                f"Заказ готов к оплате."
            )
        )

    return {"message": "Item confirmed", "item_id": item.id}


@router.patch("/{order_id}/pay", response_model=OrderRead)
async def pay_order(
        order_id: UUID,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(require_role(UserRole.CLIENT))
):
    """Клиент оплачивает заказ."""
    crud = OrderCRUD()
    order = await crud.get_with_items(db, order_id)

    if not order or order.customer_id != current_user.id:
        raise HTTPException(404, "Order not found")

    if order.status != OrderStatus.CONFIRMED:
        raise HTTPException(
            status_code=400,
            detail="Cannot pay. Wait for all partners to confirm items."
        )

    # Уведомление партнёрам, что заказ оплачен
    partner_paintings = await crud.get_partner_paintings_map(db, order_id)
    for partner_id, titles in partner_paintings.items():
        await publish_notification(
            user_id=partner_id,
            message=(
                f"Заказ №{str(order_id)[:8]} оплачен клиентом. "
                f"Можно передавать картины: {', '.join(titles)}."
            )
        )

    updated_order = await crud.update_status(db, order_id, OrderStatus.PAID)
    return updated_order


@router.patch("/{order_id}/cancel", response_model=OrderRead)
async def cancel_order(
        order_id: UUID,
        db: AsyncSession = Depends(get_db),
        current_user: User = Depends(get_current_user)  # Может клиент или админ
):
    """Отмена заказа."""
    crud = OrderCRUD()
    order = await crud.get_with_items(db, order_id)

    if not order:
        raise HTTPException(404, "Order not found")

    if current_user.role not in (UserRole.ADMIN, UserRole.CLIENT) or \
            (current_user.role == UserRole.CLIENT and order.customer_id != current_user.id):
        raise HTTPException(403, "Not allowed to cancel this order")

    if order.status == OrderStatus.PAID:
        raise HTTPException(400, "Cannot cancel already paid order")

    partner_paintings = await crud.get_partner_paintings_map(db, order_id)

    updated_order = await crud.update_status(db, order_id, OrderStatus.CANCELED)

    # Уведомления партнёрам об отмене
    for partner_id, titles in partner_paintings.items():
        await publish_notification(
            user_id=partner_id,
            message=(
                f"Заказ №{str(order_id)[:8]} отменён клиентом. "
                f"Картины снова доступны: {', '.join(titles)}."
            )
        )

    # Уведомление клиенту (подтверждение отмены)
    await publish_notification(
        user_id=str(order.customer_id),
        message=f"Ваш заказ №{str(order_id)[:8]} отменён."
    )

    return updated_order