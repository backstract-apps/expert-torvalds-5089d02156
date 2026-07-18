from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_shop_carts(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopCarts)

    shop_carts_all = query.all()
    shop_carts_all = (
        [new_data.to_dict() for new_data in shop_carts_all]
        if shop_carts_all
        else shop_carts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_carts_all": shop_carts_all},
    }
    return res


async def get_shop_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopOrders)

    shop_orders_all = query.all()
    shop_orders_all = (
        [new_data.to_dict() for new_data in shop_orders_all]
        if shop_orders_all
        else shop_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_all": shop_orders_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_catalog_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.CatalogCategories)

    catalog_categories_all = query.all()
    catalog_categories_all = (
        [new_data.to_dict() for new_data in catalog_categories_all]
        if catalog_categories_all
        else catalog_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_all": catalog_categories_all},
    }
    return res


async def get_shop_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopOrderItems)

    shop_order_items_all = query.all()
    shop_order_items_all = (
        [new_data.to_dict() for new_data in shop_order_items_all]
        if shop_order_items_all
        else shop_order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_all": shop_order_items_all},
    }
    return res


async def get_shop_cart_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopCartItems)

    shop_cart_items_all = query.all()
    shop_cart_items_all = (
        [new_data.to_dict() for new_data in shop_cart_items_all]
        if shop_cart_items_all
        else shop_cart_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_cart_items_all": shop_cart_items_all},
    }
    return res


async def get_catalog_products(
    request: Request,
    db: Session,
):

    query = db.query(models.CatalogProducts)

    catalog_products_all = query.all()
    catalog_products_all = (
        [new_data.to_dict() for new_data in catalog_products_all]
        if catalog_products_all
        else catalog_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_all": catalog_products_all},
    }
    return res


async def get_catalog_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogCategories)
    query = query.filter(and_(models.CatalogCategories.id == id))

    catalog_categories_one = query.first()

    catalog_categories_one = (
        (
            catalog_categories_one.to_dict()
            if hasattr(catalog_categories_one, "to_dict")
            else vars(catalog_categories_one)
        )
        if catalog_categories_one
        else catalog_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_one": catalog_categories_one},
    }
    return res


async def post_catalog_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCatalogCategories,
):
    category_name: str = raw_data.category_name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "description": description,
        "category_name": category_name,
        "created_at_dt": created_at_dt,
    }
    new_catalog_categories = models.CatalogCategories(**record_to_be_added)
    db.add(new_catalog_categories)
    db.commit()
    db.refresh(new_catalog_categories)
    catalog_categories_inserted_record = new_catalog_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "catalog_categories_inserted_record": catalog_categories_inserted_record
        },
    }
    return res


async def put_catalog_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCatalogCategoriesId,
):
    id: str = raw_data.id
    category_name: str = raw_data.category_name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CatalogCategories)
    query = query.filter(and_(models.CatalogCategories.id == id))
    catalog_categories_edited_record = query.first()

    if catalog_categories_edited_record:
        for key, value in {
            "id": id,
            "description": description,
            "category_name": category_name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(catalog_categories_edited_record, key, value)

        db.commit()

        db.refresh(catalog_categories_edited_record)

        catalog_categories_edited_record = (
            catalog_categories_edited_record.to_dict()
            if hasattr(catalog_categories_edited_record, "to_dict")
            else vars(catalog_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_edited_record": catalog_categories_edited_record},
    }
    return res


async def delete_catalog_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogCategories)
    query = query.filter(and_(models.CatalogCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        catalog_categories_deleted = record_to_delete.to_dict()
    else:
        catalog_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_categories_deleted": catalog_categories_deleted},
    }
    return res


async def get_catalog_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))

    catalog_products_one = query.first()

    catalog_products_one = (
        (
            catalog_products_one.to_dict()
            if hasattr(catalog_products_one, "to_dict")
            else vars(catalog_products_one)
        )
        if catalog_products_one
        else catalog_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_one": catalog_products_one},
    }
    return res


async def post_catalog_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostCatalogProducts,
):
    category_id: Union[int, float] = raw_data.category_id
    product_name: str = raw_data.product_name
    description: str = raw_data.description
    price: float = raw_data.price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    image_url: str = raw_data.image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "price": price,
        "image_url": image_url,
        "category_id": category_id,
        "description": description,
        "product_name": product_name,
        "created_at_dt": created_at_dt,
        "stock_quantity": stock_quantity,
    }
    new_catalog_products = models.CatalogProducts(**record_to_be_added)
    db.add(new_catalog_products)
    db.commit()
    db.refresh(new_catalog_products)
    catalog_products_inserted_record = new_catalog_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_inserted_record": catalog_products_inserted_record},
    }
    return res


async def put_catalog_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCatalogProductsId,
):
    id: str = raw_data.id
    category_id: Union[int, float] = raw_data.category_id
    product_name: str = raw_data.product_name
    description: str = raw_data.description
    price: float = raw_data.price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    image_url: str = raw_data.image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))
    catalog_products_edited_record = query.first()

    if catalog_products_edited_record:
        for key, value in {
            "id": id,
            "price": price,
            "image_url": image_url,
            "category_id": category_id,
            "description": description,
            "product_name": product_name,
            "created_at_dt": created_at_dt,
            "stock_quantity": stock_quantity,
        }.items():
            setattr(catalog_products_edited_record, key, value)

        db.commit()

        db.refresh(catalog_products_edited_record)

        catalog_products_edited_record = (
            catalog_products_edited_record.to_dict()
            if hasattr(catalog_products_edited_record, "to_dict")
            else vars(catalog_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_edited_record": catalog_products_edited_record},
    }
    return res


async def delete_catalog_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        catalog_products_deleted = record_to_delete.to_dict()
    else:
        catalog_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_deleted": catalog_products_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_shop_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopCartItems)
    query = query.filter(and_(models.ShopCartItems.id == id))

    shop_cart_items_one = query.first()

    shop_cart_items_one = (
        (
            shop_cart_items_one.to_dict()
            if hasattr(shop_cart_items_one, "to_dict")
            else vars(shop_cart_items_one)
        )
        if shop_cart_items_one
        else shop_cart_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_cart_items_one": shop_cart_items_one},
    }
    return res


async def post_shop_cart_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopCartItems,
):
    cart_id: Union[int, float] = raw_data.cart_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "cart_id": cart_id,
        "quantity": quantity,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_shop_cart_items = models.ShopCartItems(**record_to_be_added)
    db.add(new_shop_cart_items)
    db.commit()
    db.refresh(new_shop_cart_items)
    shop_cart_items_inserted_record = new_shop_cart_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_cart_items_inserted_record": shop_cart_items_inserted_record},
    }
    return res


async def put_shop_cart_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopCartItemsId,
):
    id: str = raw_data.id
    cart_id: Union[int, float] = raw_data.cart_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopCartItems)
    query = query.filter(and_(models.ShopCartItems.id == id))
    shop_cart_items_edited_record = query.first()

    if shop_cart_items_edited_record:
        for key, value in {
            "id": id,
            "cart_id": cart_id,
            "quantity": quantity,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(shop_cart_items_edited_record, key, value)

        db.commit()

        db.refresh(shop_cart_items_edited_record)

        shop_cart_items_edited_record = (
            shop_cart_items_edited_record.to_dict()
            if hasattr(shop_cart_items_edited_record, "to_dict")
            else vars(shop_cart_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_cart_items_edited_record": shop_cart_items_edited_record},
    }
    return res


async def delete_shop_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopCartItems)
    query = query.filter(and_(models.ShopCartItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_cart_items_deleted = record_to_delete.to_dict()
    else:
        shop_cart_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_cart_items_deleted": shop_cart_items_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """A7t-vd5dAWQi0qzif-In3I6Vqw-0LqreapmoPwTsjPw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_shop_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))

    shop_orders_one = query.first()

    shop_orders_one = (
        (
            shop_orders_one.to_dict()
            if hasattr(shop_orders_one, "to_dict")
            else vars(shop_orders_one)
        )
        if shop_orders_one
        else shop_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_one": shop_orders_one},
    }
    return res


async def post_shop_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    order_status: str = raw_data.order_status
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "order_status": order_status,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
    }
    new_shop_orders = models.ShopOrders(**record_to_be_added)
    db.add(new_shop_orders)
    db.commit()
    db.refresh(new_shop_orders)
    shop_orders_inserted_record = new_shop_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_inserted_record": shop_orders_inserted_record},
    }
    return res


async def put_shop_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    order_status: str = raw_data.order_status
    total_amount: float = raw_data.total_amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))
    shop_orders_edited_record = query.first()

    if shop_orders_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "order_status": order_status,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(shop_orders_edited_record, key, value)

        db.commit()

        db.refresh(shop_orders_edited_record)

        shop_orders_edited_record = (
            shop_orders_edited_record.to_dict()
            if hasattr(shop_orders_edited_record, "to_dict")
            else vars(shop_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_edited_record": shop_orders_edited_record},
    }
    return res


async def delete_shop_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_orders_deleted = record_to_delete.to_dict()
    else:
        shop_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_deleted": shop_orders_deleted},
    }
    return res


async def get_shop_carts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopCarts)
    query = query.filter(and_(models.ShopCarts.id == id))

    shop_carts_one = query.first()

    shop_carts_one = (
        (
            shop_carts_one.to_dict()
            if hasattr(shop_carts_one, "to_dict")
            else vars(shop_carts_one)
        )
        if shop_carts_one
        else shop_carts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_carts_one": shop_carts_one},
    }
    return res


async def post_shop_carts(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopCarts,
):
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"user_id": user_id, "created_at_dt": created_at_dt}
    new_shop_carts = models.ShopCarts(**record_to_be_added)
    db.add(new_shop_carts)
    db.commit()
    db.refresh(new_shop_carts)
    shop_carts_inserted_record = new_shop_carts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_carts_inserted_record": shop_carts_inserted_record},
    }
    return res


async def put_shop_carts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopCartsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopCarts)
    query = query.filter(and_(models.ShopCarts.id == id))
    shop_carts_edited_record = query.first()

    if shop_carts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(shop_carts_edited_record, key, value)

        db.commit()

        db.refresh(shop_carts_edited_record)

        shop_carts_edited_record = (
            shop_carts_edited_record.to_dict()
            if hasattr(shop_carts_edited_record, "to_dict")
            else vars(shop_carts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_carts_edited_record": shop_carts_edited_record},
    }
    return res


async def delete_shop_carts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopCarts)
    query = query.filter(and_(models.ShopCarts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_carts_deleted = record_to_delete.to_dict()
    else:
        shop_carts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_carts_deleted": shop_carts_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGVpa2h6aW0yMDA0QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjNhODkxNjZiMmM2NzRhZDJiY2I3ODhhMWQyMDQ5MWFjIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlNoZWlraFppbSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NTAxMTAyOSwgImV4cGlyeV90aW1lIjogMTc4NTAxMTAyOX34k983-9OrmVRKiPtwgV-idsCqCX-5K_HjAopiYyGgaocI11AwhNehVL2vcWGDFjnG9qGzYn9yUVFOOt6Mzs0B",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_26cd4523b9f7422c80c76c96c154e351",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_shop_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))

    shop_order_items_one = query.first()

    shop_order_items_one = (
        (
            shop_order_items_one.to_dict()
            if hasattr(shop_order_items_one, "to_dict")
            else vars(shop_order_items_one)
        )
        if shop_order_items_one
        else shop_order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_one": shop_order_items_one},
    }
    return res


async def post_shop_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
        "created_at_dt": created_at_dt,
    }
    new_shop_order_items = models.ShopOrderItems(**record_to_be_added)
    db.add(new_shop_order_items)
    db.commit()
    db.refresh(new_shop_order_items)
    shop_order_items_inserted_record = new_shop_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_inserted_record": shop_order_items_inserted_record},
    }
    return res


async def put_shop_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))
    shop_order_items_edited_record = query.first()

    if shop_order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(shop_order_items_edited_record, key, value)

        db.commit()

        db.refresh(shop_order_items_edited_record)

        shop_order_items_edited_record = (
            shop_order_items_edited_record.to_dict()
            if hasattr(shop_order_items_edited_record, "to_dict")
            else vars(shop_order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_edited_record": shop_order_items_edited_record},
    }
    return res


async def delete_shop_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_order_items_deleted = record_to_delete.to_dict()
    else:
        shop_order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_deleted": shop_order_items_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """A7t-vd5dAWQi0qzif-In3I6Vqw-0LqreapmoPwTsjPw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """A7t-vd5dAWQi0qzif-In3I6Vqw-0LqreapmoPwTsjPw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
