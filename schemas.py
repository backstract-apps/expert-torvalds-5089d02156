from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CatalogCategories(BaseModel):
    category_name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCatalogCategories(BaseModel):
    category_name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CatalogProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    product_name: str
    description: Optional[str]=None
    price: float
    stock_quantity: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadCatalogProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    product_name: str
    description: Optional[str]=None
    price: float
    stock_quantity: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopCartItems(BaseModel):
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    created_at_dt: Optional[Any]=None


class ReadShopCartItems(BaseModel):
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadShopCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    created_at_dt: Optional[Any]=None


class ReadShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_status: Optional[str]=None
    total_amount: float
    created_at_dt: Optional[Any]=None


class ReadShopOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_status: Optional[str]=None
    total_amount: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostCatalogCategories(BaseModel):
    category_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCatalogCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    category_name: str = Field(..., max_length=100)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCatalogProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    product_name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    stock_quantity: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCatalogProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_id: Optional[Union[int, float]]=None
    product_name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    stock_quantity: Optional[Union[int, float]]=None
    image_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopCartItems(BaseModel):
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopCartItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostShopOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_status: Optional[str]=None
    total_amount: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    order_status: Optional[str]=None
    total_amount: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopCartsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCatalogCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_catalog_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCatalogCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_catalog_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCatalogProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_catalog_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCatalogProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_catalog_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopCartsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_carts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopCartsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_carts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
